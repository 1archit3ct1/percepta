/**
 * NextAura Shared Checkout Button — React Component
 * ===================================================
 * Drop this into any repo's frontend to enable Stripe Checkout.
 *
 * Usage:
 *   import { CheckoutButton } from '@nextaura/billing';
 *   <CheckoutButton priceId="price_1abc..." label="Upgrade to Pro" />
 */

import React, { useState } from 'react';

interface CheckoutButtonProps {
  priceId: string;
  label?: string;
  customerEmail?: string;
  className?: string;
  apiUrl?: string;
}

export function CheckoutButton({
  priceId,
  label = 'Subscribe',
  customerEmail,
  className = '',
  apiUrl = '/api/v1/billing/checkout',
}: CheckoutButtonProps) {
  const [loading, setLoading] = useState(false);

  const handleCheckout = async () => {
    setLoading(true);
    try {
      const res = await fetch(apiUrl, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          price_id: priceId,
          customer_email: customerEmail,
        }),
      });
      const data = await res.json();
      if (data.checkout_url) {
        window.location.href = data.checkout_url;
      }
    } catch (err) {
      console.error('Checkout failed:', err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <button
      onClick={handleCheckout}
      disabled={loading}
      className={className}
      style={{
        padding: '0.75rem 2rem',
        background: loading ? '#B8A89A' : '#C47A5A',
        color: '#F0EAE2',
        border: 'none',
        borderRadius: 4,
        fontFamily: "'Inter', sans-serif",
        fontWeight: 600,
        fontSize: '0.85rem',
        letterSpacing: '0.05em',
        textTransform: 'uppercase' as const,
        cursor: loading ? 'wait' : 'pointer',
        transition: 'background 0.2s',
      }}
    >
      {loading ? 'Processing...' : label}
    </button>
  );
}

export default CheckoutButton;
