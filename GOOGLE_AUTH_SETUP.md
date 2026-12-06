# Google OAuth Authentication Setup Guide

SignalScout now supports Google OAuth authentication, allowing users to sign in with their Google accounts.

## Features

- ✅ **Sign in with Google** - One-click authentication
- ✅ **Auto-registration** - New users are automatically created
- ✅ **Email verification** - Only verified Google emails are accepted
- ✅ **Seamless integration** - Works alongside existing email/password login
- ✅ **Secure** - Uses Google's official OAuth 2.0 implementation

---

## Setup Instructions

### Step 1: Create Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Click **Select a project** → **New Project**
3. Enter project name: **SignalScout** (or your preferred name)
4. Click **Create**

### Step 2: Enable Google+ API

1. In the Google Cloud Console, select your project
2. Go to **APIs & Services** → **Library**
3. Search for **"Google+ API"** or **"Google Identity"**
4. Click on it and press **Enable**

### Step 3: Create OAuth 2.0 Credentials

1. Go to **APIs & Services** → **Credentials**
2. Click **Create Credentials** → **OAuth client ID**
3. If prompted, configure the OAuth consent screen:
   - **User Type:** External (for public access) or Internal (for organization only)
   - **App name:** SignalScout
   - **User support email:** Your email
   - **Developer contact:** Your email
   - Click **Save and Continue**
   - **Scopes:** No need to add any (default is sufficient)
   - Click **Save and Continue**
   - **Test users:** Add your email (for testing)
   - Click **Save and Continue**

4. Back to **Create OAuth client ID**:
   - **Application type:** Web application
   - **Name:** SignalScout Web Client
   
5. **Authorized JavaScript origins:**
   - `http://localhost:5202` (development)
   - `http://localhost:8202` (development)
   - `https://your-domain.com` (production)
   
6. **Authorized redirect URIs:**
   - `http://localhost:5202/login` (development)
   - `https://your-domain.com/login` (production)
   
7. Click **Create**

8. **Copy your credentials:**
   - **Client ID:** `1234567890-abcdefghijklmnop.apps.googleusercontent.com`
   - **Client Secret:** `GOCSPX-abcdefghijklmnop`

### Step 4: Configure SignalScout

1. Open your `.env` file in the project root
2. Add the Google OAuth credentials:

```env
# Google OAuth Authentication
GOOGLE_CLIENT_ID=YOUR_CLIENT_ID_HERE
GOOGLE_CLIENT_SECRET=YOUR_CLIENT_SECRET_HERE
GOOGLE_REDIRECT_URI=http://localhost:5202/login
```

3. Save the file

### Step 5: Install Dependencies

**Backend:**
```bash
cd backend
pip install authlib google-auth google-auth-oauthlib
```

**Frontend:**
```bash
cd frontend
npm install @google/generative-ai
```

### Step 6: Restart Application

```bash
# Stop the running application (Ctrl+C)
# Then restart
run.bat
```

---

## Production Deployment

### Update Environment Variables

For production, update your `.env` or environment variables:

```env
GOOGLE_CLIENT_ID=your_production_client_id
GOOGLE_CLIENT_SECRET=your_production_client_secret
GOOGLE_REDIRECT_URI=https://your-domain.com/login
```

### Update Google Cloud Console

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Select your project
3. Go to **APIs & Services** → **Credentials**
4. Click on your OAuth 2.0 Client ID
5. Add production URLs to:
   - **Authorized JavaScript origins:**
     - `https://your-domain.com`
   - **Authorized redirect URIs:**
     - `https://your-domain.com/login`
6. Click **Save**

### Verify OAuth Consent Screen

For production, you may need to verify your OAuth consent screen:

1. Go to **APIs & Services** → **OAuth consent screen**
2. Submit for verification (required for more than 100 users)
3. Provide necessary documentation
4. Wait for Google approval (usually 1-5 days)

---

## Usage

### For Users

1. Go to the login page: http://localhost:5202/login
2. Click **"Sign in with Google"** button
3. Select your Google account
4. Grant permissions (first time only)
5. You're logged in! ✅

### For Developers

The Google OAuth flow:

```
User clicks "Sign in with Google"
  ↓
Google Sign-In popup appears
  ↓
User selects account and grants permission
  ↓
Google returns ID token to frontend
  ↓
Frontend sends token to backend: POST /api/auth/google
  ↓
Backend verifies token with Google
  ↓
Backend creates/updates user account
  ↓
Backend returns JWT access token
  ↓
User is logged in
```

---

## API Endpoints

### Check Google OAuth Configuration

```bash
GET /api/auth/google/config
```

**Response:**
```json
{
  "enabled": true,
  "client_id": "1234567890-abcdefg.apps.googleusercontent.com"
}
```

### Login with Google

```bash
POST /api/auth/google
Content-Type: application/json

{
  "credential": "eyJhbGciOiJSUzI1NiIsImtpZCI6IjU..."
}
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 43200,
  "user": {
    "id": 1,
    "email": "user@gmail.com",
    "name": "John Doe",
    "role": "user",
    "is_active": true
  }
}
```

---

## Security Considerations

### Token Verification

- Backend verifies Google ID token with Google's servers
- Checks token audience matches your Client ID
- Ensures email is verified by Google
- Validates token signature and expiration

### User Account Creation

- New users are automatically created on first Google sign-in
- Random password is generated (not used for Google login)
- Account starts with "user" role
- Email must be verified by Google

### Data Privacy

- Only basic profile information is requested (email, name)
- No additional permissions or scopes required
- User data is stored securely in your database
- Google refresh tokens are NOT stored

---

## Troubleshooting

### "Google authentication is not configured"

**Problem:** Google Client ID is not set in environment variables.

**Solution:**
1. Check `.env` file has `GOOGLE_CLIENT_ID` set
2. Restart the application
3. Verify backend logs show Google OAuth is enabled

### "Invalid Google token"

**Problem:** Token verification failed.

**Solutions:**
- Check Client ID matches the one in Google Cloud Console
- Ensure JavaScript origins are correctly configured
- Verify redirect URIs match exactly
- Check if token hasn't expired (tokens are valid for 1 hour)

### "Email not verified with Google"

**Problem:** User's Google email is not verified.

**Solution:**
- Ask user to verify their email in Google Account settings
- Or use email/password registration instead

### "redirect_uri_mismatch" Error

**Problem:** The redirect URI doesn't match what's configured in Google Cloud Console.

**Solution:**
1. Go to Google Cloud Console → Credentials
2. Check "Authorized redirect URIs"
3. Add exact URL including protocol, domain, port, and path
4. Example: `http://localhost:5202/login` (not `http://localhost:5202`)

### Sign-In Button Not Showing

**Problem:** Google Sign-In button doesn't appear.

**Solutions:**
1. Check browser console for errors
2. Verify Google GSI script is loaded: `window.google`
3. Check CORS settings allow Google scripts
4. Ensure JavaScript is enabled
5. Try different browser or clear cache

### "403 Access Denied" After Sign-In

**Problem:** OAuth consent screen hasn't been configured properly.

**Solution:**
1. Go to Google Cloud Console → OAuth consent screen
2. Complete all required fields
3. Add test users (for development)
4. Submit for verification (for production)

---

## Testing

### Manual Testing

1. **Development:**
   ```bash
   # Start application
   run.bat
   
   # Open browser
   http://localhost:5202/login
   ```

2. **Click "Sign in with Google"**
3. Use a Google account
4. Verify successful login
5. Check user is created in database:
   ```bash
   # Connect to SQLite database
   sqlite3 data/app.db
   SELECT * FROM users WHERE email = 'your@gmail.com';
   ```

### Test Different Scenarios

- ✅ New user registration via Google
- ✅ Existing user login via Google
- ✅ Multiple Google accounts
- ✅ Cancelled sign-in
- ✅ Network errors
- ✅ Invalid tokens
- ✅ Disabled accounts

---

## Migration Guide

### Existing Users

Users who already have accounts with email/password can:
1. Continue using email/password login
2. OR link Google account by:
   - Log in with email/password
   - Use same email for Google sign-in next time
   - System automatically recognizes and links the account

### Database Changes

No database migrations required! The existing schema supports Google OAuth:
- Google users use the same `users` table
- Password field contains a random hash (not used)
- No additional columns needed

---

## Configuration Reference

### Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `GOOGLE_CLIENT_ID` | Yes | - | OAuth 2.0 Client ID from Google Cloud |
| `GOOGLE_CLIENT_SECRET` | Yes | - | OAuth 2.0 Client Secret |
| `GOOGLE_REDIRECT_URI` | No | `http://localhost:5202/login` | Redirect URI after Google sign-in |

### Frontend Configuration

The frontend automatically detects if Google OAuth is enabled by calling `/api/auth/google/config`.

If enabled, the Google Sign-In button appears on the login page.

---

## Best Practices

1. **Use HTTPS in production** - Google requires HTTPS for production apps
2. **Keep secrets secure** - Never commit credentials to git
3. **Rotate credentials** - Change Client Secret periodically
4. **Monitor usage** - Check Google Cloud Console quotas
5. **Verify users** - Only allow verified Google emails
6. **Handle errors gracefully** - Provide clear error messages
7. **Test thoroughly** - Test all authentication flows

---

## Resources

- [Google Identity Documentation](https://developers.google.com/identity)
- [OAuth 2.0 Guide](https://developers.google.com/identity/protocols/oauth2)
- [Google Sign-In for Websites](https://developers.google.com/identity/gsi/web)
- [Google Cloud Console](https://console.cloud.google.com/)

---

## Support

For Google OAuth issues:
1. Check this documentation
2. Review Google Cloud Console logs
3. Check application logs: `docker-compose logs -f`
4. Test with curl:
   ```bash
   curl http://localhost:8202/api/auth/google/config
   ```

For general authentication issues, see `docs/` or `TROUBLESHOOTING.md`.

---

**Google OAuth integration complete! Users can now sign in with their Google accounts.** 🎉
