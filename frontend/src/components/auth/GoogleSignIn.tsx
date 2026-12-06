import { useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import { toast } from "sonner";
import { useAuth } from "@/lib/auth";
import { api } from "@/lib/api";

export function GoogleSignIn() {
  const navigate = useNavigate();
  const { setToken } = useAuth();
  const [googleConfig, setGoogleConfig] = useState<any>(null);
  const scriptRef = useRef<HTMLScriptElement | null>(null);

  useEffect(() => {
    // Fetch Google OAuth config
    api
      .get("/api/auth/google/config")
      .then((res) => setGoogleConfig(res.data))
      .catch(() => setGoogleConfig({ enabled: false }));
  }, []);

  useEffect(() => {
    if (!googleConfig?.enabled) return;

    // Load Google Sign-In script
    if (window.google?.accounts) {
      initializeGoogleSignIn();
      return;
    }

    const script = document.createElement("script");
    script.src = "https://accounts.google.com/gsi/client";
    script.async = true;
    script.defer = true;
    script.onload = initializeGoogleSignIn;
    document.head.appendChild(script);
    scriptRef.current = script;

    return () => {
      if (scriptRef.current) {
        document.head.removeChild(scriptRef.current);
      }
    };
  }, [googleConfig?.enabled]);

  const initializeGoogleSignIn = () => {
    if (!window.google?.accounts || !googleConfig?.enabled) return;

    window.google.accounts.id.initialize({
      client_id: googleConfig.client_id,
      callback: handleCredentialResponse,
    });

    window.google.accounts.id.renderButton(
      document.getElementById("google-signin-button"),
      {
        theme: "outline",
        size: "large",
        width: "100%",
        text: "signin_with",
      }
    );
  };

  const handleCredentialResponse = async (response: any) => {
    try {
      const res = await api.post("/api/auth/google", {
        id_token: response.credential,
      });

      setToken(res.data.access_token);
      toast.success(`Welcome, ${res.data.user.name}`);
      navigate("/app", { replace: true });
    } catch (error) {
      toast.error("Google sign-in failed. Please try again.");
      console.error("Google sign-in error:", error);
    }
  };

  if (!googleConfig?.enabled) {
    return null;
  }

  return <div id="google-signin-button" />;
}

// Extend Window interface for Google Sign-In
declare global {
  interface Window {
    google?: {
      accounts: {
        id: {
          initialize: (config: any) => void;
          renderButton: (element: HTMLElement | null, config: any) => void;
          prompt: () => void;
        };
      };
    };
  }
}
