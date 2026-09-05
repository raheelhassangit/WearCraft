import stripe
from django.conf import settings
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from cart.utils import get_cart
from .models import Order, OrderItem
from .forms import CheckoutForm, OrderTrackingForm
from .utils import create_checkout_session

stripe.api_key = settings.STRIPE_SECRET_KEY


def checkout(request):
    cart = get_cart(request, create=False)
    if not cart or not cart.items.exists():
        messages.info(request, "Your cart is empty.")
        return redirect("cart:detail")

    if request.method == "POST":
        form = CheckoutForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.session_key = request.session.session_key or ""
            order.subtotal = cart.subtotal
            order.save()

            for cart_item in cart.items.all():
                OrderItem.objects.create(
                    order=order,
                    display_name=cart_item.display_name,
                    display_meta=cart_item.display_meta,
                    quantity=cart_item.quantity,
                    unit_price=cart_item.unit_price,
                )

            session = create_checkout_session(order, request)
            order.stripe_checkout_session_id = session.id
            order.save()

            return redirect(session.url)
    else:
        form = CheckoutForm()

    return render(request, "orders/checkout.html", {"form": form, "cart": cart})


def order_success(request, order_id):
    order = get_object_or_404(Order, pk=order_id)
    session_id = request.GET.get("session_id")

    if session_id and order.status != Order.STATUS_PAID:
        session = stripe.checkout.Session.retrieve(session_id)
        if session.payment_status == "paid":
            order.status = Order.STATUS_PAID
            order.save()

            cart = get_cart(request, create=False)
            if cart:
                cart.items.all().delete()

    return render(request, "orders/success.html", {"order": order})


def order_cancel(request, order_id):
    order = get_object_or_404(Order, pk=order_id)
    return render(request, "orders/cancel.html", {"order": order})

def track_order(request):
    order = None
    searched = False

    if request.method == "POST":
        form = OrderTrackingForm(request.POST)
        searched = True
        if form.is_valid():
            order = Order.objects.filter(
                pk=form.cleaned_data["order_number"],
                email__iexact=form.cleaned_data["email"],
            ).first()
    else:
        form = OrderTrackingForm()

    return render(request, "orders/track.html", {
        "form": form,
        "order": order,
        "searched": searched,
    })