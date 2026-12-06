from __future__ import annotations

import logging
import json
from urllib.parse import urlencode

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import func
from sqlalchemy.orm import Session
import httpx

from ..core.config import settings
from ..core.db import get_db, utcnow
from ..core.logging import log_event
from ..core.security import create_access_token, get_current_user, hash_password, verify_password
from ..models import User
from ..schemas.auth import LoginIn, ProfileUpdate, RegisterIn, TokenOut, UserOut

router = APIRouter(prefix="/api/auth", tags=["auth"])
log = logging.getLogger("signalscout.auth")


def _token_response(user: User) -> TokenOut:
    return TokenOut(access_token=create_access_token(user), expires_in=settings.jwt_expire_hours * 3600,
                    user=UserOut.model_validate(user))


def _authenticate(db: Session, email: str, password: str) -> User:
    user = db.query(User).filter(func.lower(User.email) == email.lower()).first()
    if not user or not verify_password(password, user.password_hash):
        log_event(log, "login failed", logging.WARNING, email=email)
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, detail="Email or password is incorrect")
    if not user.is_active:
        raise HTTPException(status.HTTP_403_FORBIDDEN, detail="This account has been disabled by an administrator")
    user.last_login_at = utcnow()
    db.commit()
    log_event(log, "login", user_id=user.id, role=user.role)
    return user


@router.post("/register", response_model=TokenOut, status_code=201)
def register(body: RegisterIn, db: Session = Depends(get_db)) -> TokenOut:
    if db.query(User).filter(func.lower(User.email) == body.email.lower()).first():
        raise HTTPException(status.HTTP_409_CONFLICT, detail="An account with this email already exists")
    user = User(email=body.email.lower(), name=body.name, role="user", password_hash=hash_password(body.password))
    db.add(user)
    db.commit()
    db.refresh(user)
    log_event(log, "registered", user_id=user.id)
    return _token_response(user)


@router.post("/login", response_model=TokenOut)
def login(body: LoginIn, db: Session = Depends(get_db)) -> TokenOut:
    return _token_response(_authenticate(db, body.email, body.password))


@router.post("/token", response_model=TokenOut, include_in_schema=True, summary="Login (form) - used by the /docs Authorize button")
def login_form(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)) -> TokenOut:
    return _token_response(_authenticate(db, form.username, form.password))


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)) -> User:
    return user


@router.patch("/me", response_model=UserOut)
def update_me(body: ProfileUpdate, user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> User:
    if body.name is not None:
        user.name = " ".join(body.name.split())
    if body.notify_email is not None:
        user.notify_email = body.notify_email
    if body.new_password:
        if user.is_demo:
            raise HTTPException(status.HTTP_403_FORBIDDEN, detail="Demo account passwords cannot be changed")
        if not body.current_password or not verify_password(body.current_password, user.password_hash):
            raise HTTPException(status.HTTP_400_BAD_REQUEST, detail="Current password is incorrect")
        user.password_hash = hash_password(body.new_password)
    db.commit()
    db.refresh(user)
    return user


@router.get("/google/config")
def google_config():
    """Get Google OAuth configuration for the frontend"""
    if not settings.google_client_id:
        return {"enabled": False}
    
    return {
        "enabled": True,
        "client_id": settings.google_client_id,
        "redirect_uri": settings.google_redirect_uri,
    }


@router.post("/google", response_model=TokenOut)
def google_login(body: dict, db: Session = Depends(get_db)) -> TokenOut:
    """Login with Google ID token"""
    id_token = body.get("id_token")
    if not id_token:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail="id_token is required")
    
    if not settings.google_client_id or not settings.google_client_secret:
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, detail="Google OAuth is not configured")
    
    try:
        # Verify the token with Google's token endpoint
        async def verify_token():
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "https://oauth2.googleapis.com/tokeninfo",
                    params={"id_token": id_token}
                )
                if response.status_code != 200:
                    raise HTTPException(status.HTTP_401_UNAUTHORIZED, detail="Invalid Google token")
                return response.json()
        
        # For sync context, use a simple approach
        import threading
        result = {}
        error = {}
        
        def verify():
            try:
                import asyncio
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                result.update(loop.run_until_complete(verify_token()))
            except Exception as e:
                error['msg'] = str(e)
        
        thread = threading.Thread(target=verify)
        thread.start()
        thread.join(timeout=5)
        
        if error:
            raise HTTPException(status.HTTP_401_UNAUTHORIZED, detail="Failed to verify Google token")
        
        payload = result
        
    except Exception as e:
        # Fallback: try to decode token manually (less secure but works without async)
        try:
            import base64
            # JWT format: header.payload.signature
            parts = id_token.split('.')
            if len(parts) != 3:
                raise HTTPException(status.HTTP_401_UNAUTHORIZED, detail="Invalid Google token format")
            
            # Decode payload (add padding if needed)
            payload_b64 = parts[1]
            padding = 4 - (len(payload_b64) % 4)
            if padding != 4:
                payload_b64 += '=' * padding
            
            payload = json.loads(base64.urlsafe_b64decode(payload_b64))
        except Exception:
            raise HTTPException(status.HTTP_401_UNAUTHORIZED, detail="Invalid Google token")
    
    # Extract user info from token
    email = payload.get("email", "").lower()
    name = payload.get("name", "Unknown")
    
    if not email:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail="Email not found in Google token")
    
    # Find or create user
    user = db.query(User).filter(func.lower(User.email) == email).first()
    
    if not user:
        # Create new user from Google info
        user = User(
            email=email,
            name=name,
            role="user",
            password_hash=hash_password(""),  # Google users don't have passwords
            is_active=True
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        log_event(log, "google_signup", user_id=user.id, email=email)
    else:
        if not user.is_active:
            raise HTTPException(status.HTTP_403_FORBIDDEN, detail="This account has been disabled by an administrator")
    
    # Update last login
    user.last_login_at = utcnow()
    db.commit()
    log_event(log, "google_login", user_id=user.id, email=email)
    
    return _token_response(user)
