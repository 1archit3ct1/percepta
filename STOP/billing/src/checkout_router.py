"""
NextAura Checkout Router — FastAPI endpoint for creating Stripe Checkout sessions
==================================================================================
Mount in any repo:
    from nextaura_billing.checkout_router import create_checkout_router
    app.include_router(create_checkout_router())
"""

import os
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from .stripe_billing import StripeBilling


class CheckoutRequest(BaseModel):
    price_id: str
    customer_email: str = ""
    success_url: str = ""
    cancel_url: str = ""


def create_checkout_router(
    default_success_url: str = "",
    default_cancel_url: str = "",
    trial_days: int = 14,
) -> APIRouter:
    """Factory that creates a checkout router."""
    router = APIRouter(prefix="/billing", tags=["billing"])

    app_url = os.environ.get("APP_URL", "http://localhost:3000")
    success = default_success_url or f"{app_url}/success"
    cancel = default_cancel_url or f"{app_url}/cancel"

    @router.post("/checkout")
    async def create_checkout(req: CheckoutRequest):
        try:
            billing = StripeBilling()
            session = billing.create_checkout_session(
                price_id=req.price_id,
                customer_email=req.customer_email,
                success_url=req.success_url or success,
                cancel_url=req.cancel_url or cancel,
                trial_days=trial_days,
            )
            return {"checkout_url": session.url, "session_id": session.id}
        except Exception as e:
            raise HTTPException(400, f"Checkout failed: {e}")

    @router.post("/portal")
    async def create_portal(customer_id: str, return_url: str = ""):
        try:
            billing = StripeBilling()
            session = billing.create_portal_session(
                customer_id=customer_id,
                return_url=return_url or app_url,
            )
            return {"portal_url": session.url}
        except Exception as e:
            raise HTTPException(400, f"Portal session failed: {e}")

    return router
