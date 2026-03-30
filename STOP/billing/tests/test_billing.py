"""Tests for NextAura Shared Billing Module."""
import os, json, pytest

# ── Test 1: Module imports cleanly ────────────────────────────────────────────
def test_imports():
    from billing.src import StripeBilling, ProductConfig, PriceTier
    from billing.src import create_webhook_router, create_checkout_router
    assert StripeBilling is not None
    assert ProductConfig is not None

# ── Test 2: StripeBilling raises without key ──────────────────────────────────
def test_billing_requires_key():
    os.environ.pop("STRIPE_SECRET_KEY", None)
    from billing.src.stripe_billing import StripeBilling
    with pytest.raises(ValueError, match="STRIPE_SECRET_KEY"):
        StripeBilling()

# ── Test 3: StripeBilling initializes with key ────────────────────────────────
def test_billing_init_with_key():
    from billing.src.stripe_billing import StripeBilling
    b = StripeBilling(secret_key="sk_test_fake_for_testing_only")
    assert b.secret_key == "sk_test_fake_for_testing_only"

# ── Test 4: ProductConfig dataclass works ─────────────────────────────────────
def test_product_config():
    from billing.src.stripe_billing import ProductConfig
    p = ProductConfig(repo_name="percepta", display_name="Percepta")
    assert p.repo_name == "percepta"
    assert p.tiers == []

# ── Test 5: PriceTier dataclass works ─────────────────────────────────────────
def test_price_tier():
    from billing.src.stripe_billing import PriceTier
    t = PriceTier(name="Pro", stripe_price_id="", amount_cents=2900)
    assert t.interval == "month"
    assert t.trial_days == 14
    assert t.metered is False

# ── Test 6: Webhook handler routes known events ──────────────────────────────
def test_webhook_handler_checkout_completed():
    from billing.src.stripe_billing import StripeBilling
    event = {
        "type": "checkout.session.completed",
        "data": {"object": {"customer_email": "test@test.com", "subscription": "sub_123"}}
    }
    result = StripeBilling.handle_webhook_event(event)
    assert result["action"] == "activate_subscription"
    assert result["customer_email"] == "test@test.com"

def test_webhook_handler_payment_failed():
    from billing.src.stripe_billing import StripeBilling
    event = {
        "type": "invoice.payment_failed",
        "data": {"object": {"subscription": "sub_123", "customer_email": "test@test.com"}}
    }
    result = StripeBilling.handle_webhook_event(event)
    assert result["action"] == "payment_failed"

def test_webhook_handler_unhandled():
    from billing.src.stripe_billing import StripeBilling
    event = {"type": "some.unknown.event", "data": {"object": {}}}
    result = StripeBilling.handle_webhook_event(event)
    assert result["action"] == "unhandled"

# ── Test 7: Checkout router creates properly ──────────────────────────────────
def test_checkout_router_creates():
    from billing.src.checkout_router import create_checkout_router
    router = create_checkout_router()
    routes = [r.path for r in router.routes]
    assert "/billing/checkout" in routes or any("checkout" in r for r in routes)

# ── Test 8: Webhook router creates properly ───────────────────────────────────
def test_webhook_router_creates():
    from billing.src.webhook_router import create_webhook_router
    router = create_webhook_router(webhook_secret="whsec_test")
    routes = [r.path for r in router.routes]
    assert "/billing/webhook" in routes or any("webhook" in r for r in routes)

# ── Test 9: CheckoutButton component exists ───────────────────────────────────
def test_checkout_button_exists():
    import pathlib
    component = pathlib.Path(__file__).parent.parent / "src" / "CheckoutButton.tsx"
    assert component.exists()
    content = component.read_text()
    assert "CheckoutButton" in content
    assert "priceId" in content
    assert "stripe" in content.lower() or "checkout" in content.lower()
