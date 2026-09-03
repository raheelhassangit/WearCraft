import stripe
from django.conf import settings

stripe.api_key = settings.STRIPE_SECRET_KEY


def create_checkout_session(order, request):
    line_items = []
    for item in order.items.all():
        line_items.append({
            "price_data": {
                "currency": "pkr",
                "product_data": {"name": item.display_name},
                "unit_amount": int(round(item.unit_price * 100)),  # Stripe expects the smallest currency unit
            },
            "quantity": item.quantity,
        })

    success_url = request.build_absolute_uri(f"/orders/success/{order.pk}/") + "?session_id={CHECKOUT_SESSION_ID}"
    cancel_url = request.build_absolute_uri(f"/orders/cancel/{order.pk}/")

    session = stripe.checkout.Session.create(
        payment_method_types=["card"],
        line_items=line_items,
        mode="payment",
        customer_email=order.email,
        success_url=success_url,
        cancel_url=cancel_url,
        metadata={"order_id": order.pk},
    )
    return session