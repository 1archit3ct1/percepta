"""
NextAura Shared Billing Module — Stripe Integration
====================================================
Provides: Checkout sessions, webhook handling, metered usage, product/price management.
Every repo imports this module and registers its own product/price IDs.

Usage:
    from nextaura_billing import StripeBilling
    billing = StripeBilling()  # reads STRIPE_SECRET_KEY from env
    session = await billing.create_checkout("percepta_pro_monthly", customer_email="user@example.com")
"""

import os
import stripe
from typing import Optional
from dataclasses import dataclass, field


@dataclass
class PriceTier:
    """Defines a pricing tier for a NextAura product."""
    name: str                   # e.g. "Pro", "Enterprise"
    stripe_price_id: str        # e.g. "price_1abc..."
    amount_cents: int           # e.g. 2900 = $29.00
    interval: str = "month"     # "month" or "year"
    metered: bool = False       # True for usage-based billing
    trial_days: int = 14


@dataclass
class ProductConfig:
    """Defines a NextAura product (one per repo)."""
    repo_name: str              # e.g. "percepta"
    display_name: str           # e.g. "Percepta — Autonomous Video Intelligence"
    stripe_product_id: str = "" # Set after creation
    tiers: list = field(default_factory=list)


class StripeBilling:
    """Shared Stripe billing interface for all NextAura repos."""

    def __init__(self, secret_key: Optional[str] = None):
        self.secret_key = secret_key or os.environ.get("STRIPE_SECRET_KEY", "")
        if not self.secret_key:
            raise ValueError(
                "STRIPE_SECRET_KEY not set. "
                "Copy .env.template to .env and add your Stripe secret key."
            )
        stripe.api_key = self.secret_key
        self._products: dict[str, ProductConfig] = {}

    # ── Product Registration ──────────────────────────────────────────────────

    def register_product(self, config: ProductConfig) -> ProductConfig:
        """Register a product in Stripe (idempotent — finds existing or creates new)."""
        existing = stripe.Product.search(
            query=f"metadata['repo_name']:'{config.repo_name}'"
        )
        if existing.data:
            config.stripe_product_id = existing.data[0].id
        else:
            product = stripe.Product.create(
                name=config.display_name,
                metadata={"repo_name": config.repo_name, "platform": "nextaura"},
            )
            config.stripe_product_id = product.id

        self._products[config.repo_name] = config
        return config

    def register_price_tier(self, repo_name: str, tier: PriceTier) -> PriceTier:
        """Create a price tier for a registered product."""
        config = self._products.get(repo_name)
        if not config:
            raise ValueError(f"Product '{repo_name}' not registered. Call register_product first.")

        price_params = {
            "product": config.stripe_product_id,
            "currency": "usd",
            "metadata": {"repo_name": repo_name, "tier": tier.name},
        }

        if tier.metered:
            price_params["recurring"] = {
                "interval": tier.interval,
                "usage_type": "metered",
            }
            price_params["unit_amount"] = tier.amount_cents
        else:
            price_params["unit_amount"] = tier.amount_cents
            price_params["recurring"] = {"interval": tier.interval}

        price = stripe.Price.create(**price_params)
        tier.stripe_price_id = price.id
        config.tiers.append(tier)
        return tier

    # ── Checkout ──────────────────────────────────────────────────────────────

    def create_checkout_session(
        self,
        price_id: str,
        customer_email: str,
        success_url: str = "http://localhost:3000/success",
        cancel_url: str = "http://localhost:3000/cancel",
        trial_days: int = 14,
    ) -> stripe.checkout.Session:
        """Create a Stripe Checkout session for subscription signup."""
        params = {
            "mode": "subscription",
            "payment_method_types": ["card"],
            "line_items": [{"price": price_id, "quantity": 1}],
            "success_url": success_url + "?session_id={CHECKOUT_SESSION_ID}",
            "cancel_url": cancel_url,
            "customer_email": customer_email,
            "metadata": {"platform": "nextaura"},
        }
        if trial_days > 0:
            params["subscription_data"] = {
                "trial_period_days": trial_days,
            }
        return stripe.checkout.Session.create(**params)

    # ── Metered Usage ─────────────────────────────────────────────────────────

    def report_usage(
        self, subscription_item_id: str, quantity: int, timestamp: Optional[int] = None
    ) -> stripe.SubscriptionItem:
        """Report metered usage for GPU hours, inference calls, etc."""
        params = {
            "quantity": quantity,
            "action": "increment",
        }
        if timestamp:
            params["timestamp"] = timestamp
        return stripe.SubscriptionItem.create_usage_record(
            subscription_item_id, **params
        )

    # ── Webhook Handling ──────────────────────────────────────────────────────

    @staticmethod
    def verify_webhook(payload: bytes, sig_header: str, webhook_secret: str) -> dict:
        """Verify and parse a Stripe webhook event."""
        event = stripe.Webhook.construct_event(payload, sig_header, webhook_secret)
        return event

    @staticmethod
    def handle_webhook_event(event: dict) -> dict:
        """Route webhook events to handlers. Returns action dict."""
        event_type = event["type"]
        data = event["data"]["object"]

        handlers = {
            "checkout.session.completed": lambda d: {
                "action": "activate_subscription",
                "customer_email": d.get("customer_email"),
                "subscription_id": d.get("subscription"),
            },
            "invoice.paid": lambda d: {
                "action": "confirm_payment",
                "subscription_id": d.get("subscription"),
                "amount_paid": d.get("amount_paid"),
            },
            "invoice.payment_failed": lambda d: {
                "action": "payment_failed",
                "subscription_id": d.get("subscription"),
                "customer_email": d.get("customer_email"),
            },
            "customer.subscription.deleted": lambda d: {
                "action": "cancel_subscription",
                "subscription_id": d.get("id"),
            },
            "customer.subscription.updated": lambda d: {
                "action": "update_subscription",
                "subscription_id": d.get("id"),
                "status": d.get("status"),
            },
        }

        handler = handlers.get(event_type, lambda d: {"action": "unhandled", "type": event_type})
        return handler(data)

    # ── Customer Portal ───────────────────────────────────────────────────────

    def create_portal_session(
        self, customer_id: str, return_url: str = "http://localhost:3000/dashboard"
    ) -> stripe.billing_portal.Session:
        """Create a Stripe Customer Portal session for self-service billing management."""
        return stripe.billing_portal.Session.create(
            customer=customer_id,
            return_url=return_url,
        )
