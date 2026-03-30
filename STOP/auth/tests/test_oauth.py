"""Tests for NextAura OAuth2 Middleware."""
import os, pytest


def test_imports():
    from auth.src import PROVIDERS, OAuthProvider, build_authorize_url, create_auth_router
    assert PROVIDERS is not None


def test_providers_registered():
    from auth.src import PROVIDERS
    assert "github" in PROVIDERS
    assert "linkedin" in PROVIDERS
    assert "supabase" in PROVIDERS
    assert "vercel" in PROVIDERS


def test_provider_not_configured_without_env():
    for key in ["GITHUB_CLIENT_ID", "GITHUB_CLIENT_SECRET"]:
        os.environ.pop(key, None)
    from auth.src.oauth_middleware import OAuthProvider
    p = OAuthProvider(name="test", authorize_url="", token_url="", userinfo_url="")
    assert p.configured is False


def test_provider_configured_with_env():
    from auth.src.oauth_middleware import OAuthProvider
    p = OAuthProvider(
        name="test", authorize_url="", token_url="", userinfo_url="",
        client_id="test_id", client_secret="test_secret",
    )
    assert p.configured is True


def test_pkce_pair():
    from auth.src import generate_pkce_pair
    verifier, challenge = generate_pkce_pair()
    assert len(verifier) > 40
    assert len(challenge) > 20
    assert verifier != challenge


def test_build_authorize_url():
    os.environ["GITHUB_CLIENT_ID"] = "test_client_id"
    os.environ["GITHUB_CLIENT_SECRET"] = "test_client_secret"
    # Need to reimport to pick up env vars
    import importlib
    import auth.src.oauth_middleware as mod
    importlib.reload(mod)
    url, session = mod.build_authorize_url("github", "http://localhost:3000/callback")
    assert "github.com/login/oauth/authorize" in url
    assert "client_id=test_client_id" in url
    assert "state" in session
    assert "code_verifier" in session  # PKCE enabled by default
    os.environ.pop("GITHUB_CLIENT_ID")
    os.environ.pop("GITHUB_CLIENT_SECRET")


def test_build_authorize_url_unknown_provider():
    from auth.src.oauth_middleware import build_authorize_url
    with pytest.raises(ValueError, match="Unknown provider"):
        build_authorize_url("fakeprovider", "http://localhost")


def test_auth_router_creates():
    from auth.src import create_auth_router
    router = create_auth_router()
    paths = [r.path for r in router.routes]
    assert any("status" in p for p in paths)
    assert any("login" in p for p in paths)
    assert any("callback" in p for p in paths)


def test_oauth_disabled_by_default():
    os.environ.pop("OAUTH_ENABLED", None)
    import importlib
    import auth.src.oauth_middleware as mod
    importlib.reload(mod)
    assert mod.OAUTH_ENABLED is False
