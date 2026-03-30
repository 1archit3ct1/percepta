"""
NextAura OAuth2 Middleware (Scaffolded — Inactive Until Launch)
===============================================================
Industry-standard OAuth 2.0 Authorization Code Flow with PKCE.

Supports:
  - GitHub (QVRM3 app — client ID/secret in vault)
  - LinkedIn (client ID/secret in vault)
  - Supabase Auth (built-in, uses Supabase client keys)
  - Vercel (client ID/secret in vault)

Activation:
  1. Set OAUTH_ENABLED=true in .env
  2. Register redirect URIs in each provider's dashboard
  3. Set the client IDs and secrets in .env

Until OAUTH_ENABLED=true, all auth checks return a pass-through (no blocking).
"""

import os
import secrets
import hashlib
import base64
from dataclasses import dataclass, field
from typing import Optional
from urllib.parse import urlencode


# ── Configuration ─────────────────────────────────────────────────────────────

OAUTH_ENABLED = os.environ.get("OAUTH_ENABLED", "false").lower() == "true"


@dataclass
class OAuthProvider:
    """Configuration for a single OAuth2 provider."""
    name: str
    authorize_url: str
    token_url: str
    userinfo_url: str
    client_id: str = ""
    client_secret: str = ""
    scopes: list = field(default_factory=list)
    redirect_uri: str = ""

    @property
    def configured(self) -> bool:
        return bool(self.client_id and self.client_secret)


# ── Provider Registry ────────────────────────────────────────────────────────

PROVIDERS = {
    "github": OAuthProvider(
        name="GitHub",
        authorize_url="https://github.com/login/oauth/authorize",
        token_url="https://github.com/login/oauth/access_token",
        userinfo_url="https://api.github.com/user",
        client_id=os.environ.get("GITHUB_CLIENT_ID", ""),
        client_secret=os.environ.get("GITHUB_CLIENT_SECRET", ""),
        scopes=["read:user", "user:email"],
    ),
    "linkedin": OAuthProvider(
        name="LinkedIn",
        authorize_url="https://www.linkedin.com/oauth/v2/authorization",
        token_url="https://www.linkedin.com/oauth/v2/accessToken",
        userinfo_url="https://api.linkedin.com/v2/userinfo",
        client_id=os.environ.get("LINKEDIN_CLIENT_ID", ""),
        client_secret=os.environ.get("LINKEDIN_CLIENT_SECRET", ""),
        scopes=["openid", "profile", "email"],
    ),
    "supabase": OAuthProvider(
        name="Supabase",
        authorize_url="",  # Supabase uses its own auth flow
        token_url="",
        userinfo_url="",
        client_id=os.environ.get("SUPABASE_CLIENT_ID", ""),
        client_secret=os.environ.get("SUPABASE_CLIENT_SECRET", ""),
        scopes=[],
    ),
    "vercel": OAuthProvider(
        name="Vercel",
        authorize_url="https://vercel.com/integrations/oauth/authorize",
        token_url="https://api.vercel.com/v2/oauth/access_token",
        userinfo_url="https://api.vercel.com/v2/user",
        client_id=os.environ.get("VERCEL_CLIENT_ID", ""),
        client_secret=os.environ.get("VERCEL_CLIENT_SECRET", ""),
        scopes=[],
    ),
}


# ── PKCE Helpers ──────────────────────────────────────────────────────────────

def generate_pkce_pair() -> tuple[str, str]:
    """Generate a PKCE code_verifier and code_challenge pair."""
    verifier = secrets.token_urlsafe(64)
    challenge = base64.urlsafe_b64encode(
        hashlib.sha256(verifier.encode()).digest()
    ).rstrip(b"=").decode()
    return verifier, challenge


# ── Authorization URL Builder ─────────────────────────────────────────────────

def build_authorize_url(
    provider_name: str,
    redirect_uri: str,
    state: Optional[str] = None,
    use_pkce: bool = True,
) -> tuple[str, dict]:
    """
    Build the OAuth2 authorization URL for a provider.
    Returns (url, session_data) where session_data should be stored server-side.
    """
    provider = PROVIDERS.get(provider_name)
    if not provider:
        raise ValueError(f"Unknown provider: {provider_name}")
    if not provider.configured:
        raise ValueError(f"Provider '{provider_name}' not configured. Set client ID/secret in .env")

    state = state or secrets.token_urlsafe(32)
    session_data = {"state": state, "provider": provider_name}

    params = {
        "client_id": provider.client_id,
        "redirect_uri": redirect_uri,
        "response_type": "code",
        "state": state,
    }

    if provider.scopes:
        params["scope"] = " ".join(provider.scopes)

    if use_pkce:
        verifier, challenge = generate_pkce_pair()
        params["code_challenge"] = challenge
        params["code_challenge_method"] = "S256"
        session_data["code_verifier"] = verifier

    url = f"{provider.authorize_url}?{urlencode(params)}"
    return url, session_data


# ── Token Exchange ────────────────────────────────────────────────────────────

async def exchange_code_for_token(
    provider_name: str,
    code: str,
    redirect_uri: str,
    code_verifier: Optional[str] = None,
) -> dict:
    """
    Exchange an authorization code for an access token.
    Returns the token response dict.
    """
    import httpx

    provider = PROVIDERS.get(provider_name)
    if not provider:
        raise ValueError(f"Unknown provider: {provider_name}")

    data = {
        "client_id": provider.client_id,
        "client_secret": provider.client_secret,
        "code": code,
        "redirect_uri": redirect_uri,
        "grant_type": "authorization_code",
    }
    if code_verifier:
        data["code_verifier"] = code_verifier

    headers = {"Accept": "application/json"}

    async with httpx.AsyncClient() as client:
        resp = await client.post(provider.token_url, data=data, headers=headers)
        resp.raise_for_status()
        return resp.json()


# ── User Info Fetch ───────────────────────────────────────────────────────────

async def fetch_user_info(provider_name: str, access_token: str) -> dict:
    """Fetch user profile from the provider's userinfo endpoint."""
    import httpx

    provider = PROVIDERS.get(provider_name)
    if not provider or not provider.userinfo_url:
        raise ValueError(f"No userinfo URL for provider: {provider_name}")

    headers = {"Authorization": f"Bearer {access_token}"}

    async with httpx.AsyncClient() as client:
        resp = await client.get(provider.userinfo_url, headers=headers)
        resp.raise_for_status()
        return resp.json()


# ── FastAPI Middleware ────────────────────────────────────────────────────────

def create_auth_router():
    """
    Create a FastAPI router with /auth/login/{provider} and /auth/callback/{provider}.
    INACTIVE unless OAUTH_ENABLED=true in .env.
    """
    from fastapi import APIRouter, HTTPException, Request
    from fastapi.responses import RedirectResponse

    router = APIRouter(prefix="/auth", tags=["auth"])

    # In-memory session store (replace with Redis/DB in production)
    _sessions: dict[str, dict] = {}

    @router.get("/status")
    async def auth_status():
        return {
            "oauth_enabled": OAUTH_ENABLED,
            "providers": {
                name: {"configured": p.configured, "name": p.name}
                for name, p in PROVIDERS.items()
            },
        }

    @router.get("/login/{provider}")
    async def login(provider: str, request: Request):
        if not OAUTH_ENABLED:
            return {"message": "OAuth is disabled. Set OAUTH_ENABLED=true in .env to activate."}

        app_url = os.environ.get("APP_URL", "http://localhost:3000")
        redirect_uri = f"{app_url}/auth/callback/{provider}"

        try:
            url, session_data = build_authorize_url(provider, redirect_uri)
        except ValueError as e:
            raise HTTPException(400, str(e))

        _sessions[session_data["state"]] = session_data
        return RedirectResponse(url)

    @router.get("/callback/{provider}")
    async def callback(provider: str, code: str = "", state: str = ""):
        if not OAUTH_ENABLED:
            raise HTTPException(403, "OAuth disabled")

        session_data = _sessions.pop(state, None)
        if not session_data:
            raise HTTPException(400, "Invalid state parameter")

        app_url = os.environ.get("APP_URL", "http://localhost:3000")
        redirect_uri = f"{app_url}/auth/callback/{provider}"

        try:
            token_data = await exchange_code_for_token(
                provider, code, redirect_uri,
                code_verifier=session_data.get("code_verifier"),
            )
            access_token = token_data.get("access_token", "")
            user_info = await fetch_user_info(provider, access_token)
            return {"user": user_info, "provider": provider}
        except Exception as e:
            raise HTTPException(400, f"OAuth callback failed: {e}")

    return router
