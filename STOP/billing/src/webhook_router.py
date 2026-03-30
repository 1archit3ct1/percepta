"""
NextAura Webhook Router — FastAPI endpoint for Stripe webhooks
===============================================================
Mount this router in any repo's FastAPI app:

    from nextaura_billing.webhook_router import create_webhook_router
    app.include_router(create_webhook_router(webhook_secret="whsec_..."))
"""

import os
from fastapi import APIRouter, Request, HTTPException
from .stripe_billing import StripeBilling


def create_webhook_router(webhook_secret: str = "") -> APIRouter:
    """Factory that creates a webhook router with the given secret."""
    router = APIRouter(prefix="/billing", tags=["billing"])
    secret = webhook_secret or os.environ.get("STRIPE_WEBHOOK_SECRET", "")

    @router.post("/webhook")
    async def stripe_webhook(request: Request):
        payload = await request.body()
        sig_header = request.headers.get("stripe-signature", "")

        if not secret:
            raise HTTPException(500, "STRIPE_WEBHOOK_SECRET not configured")

        try:
            event = StripeBilling.verify_webhook(payload, sig_header, secret)
        except Exception as e:
            raise HTTPException(400, f"Webhook verification failed: {e}")

        result = StripeBilling.handle_webhook_event(event)

        # Log the action — each repo can extend this with its own logic
        print(f"[billing] Webhook: {result['action']} — {result}")

        return {"status": "ok", "action": result["action"]}

    @router.get("/health")
    async def billing_health():
        return {"status": "ok", "stripe_configured": bool(secret)}

    return router
