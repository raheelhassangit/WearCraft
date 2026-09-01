from django.http import JsonResponse, HttpResponse
from django.shortcuts import render, get_object_or_404
from django.views.decorators.http import require_POST
from django.views.decorators.cache import never_cache
from catalog.models import ProductVariant
from outfits.models import Collection
from .utils import get_cart
from .models import CartItem


def cart_detail(request):
    cart = get_cart(request, create=False)
    return render(request, "cart/cart_detail.html", {"cart": cart})


@require_POST
def cart_add(request):
    variant_id = request.POST.get("variant_id")
    quantity = int(request.POST.get("quantity", 1))

    variant = get_object_or_404(ProductVariant, pk=variant_id, is_active=True)
    if variant.stock < quantity:
        return JsonResponse({"success": False, "error": "Not enough stock available."}, status=400)

    cart = get_cart(request, create=True)
    item, created = CartItem.objects.get_or_create(
        cart=cart, product_variant=variant,
        defaults={"quantity": quantity, "unit_price": variant.price},
    )
    if not created:
        item.quantity += quantity
        item.save()

    return JsonResponse({"success": True, "cart_count": cart.total_items})


@require_POST
def cart_add_bundle(request):
    collection_id = request.POST.get("collection_id")
    collection = get_object_or_404(Collection, pk=collection_id, is_active=True)

    cart = get_cart(request, create=True)
    item, created = CartItem.objects.get_or_create(
        cart=cart, collection=collection,
        defaults={"quantity": 1, "unit_price": collection.bundle_price},
    )
    if not created:
        item.quantity += 1
        item.save()

    return JsonResponse({"success": True, "cart_count": cart.total_items})


@require_POST
def cart_update(request, item_id):
    cart = get_cart(request, create=False)
    item = get_object_or_404(CartItem, pk=item_id, cart=cart)
    quantity = int(request.POST.get("quantity", 1))

    if quantity <= 0:
        item.delete()
        return JsonResponse({
            "success": True,
            "quantity": 0,
            "cart_count": cart.total_items,
            "subtotal": str(cart.subtotal),
        })

    if item.product_variant and quantity > item.product_variant.stock:
        quantity = item.product_variant.stock
        if quantity == 0:
            item.delete()
            return JsonResponse({
                "success": False,
                "error": "This item is now out of stock.",
                "quantity": 0,
                "cart_count": cart.total_items,
                "subtotal": str(cart.subtotal),
            })

    item.quantity = quantity
    item.save()

    return JsonResponse({
        "success": True,
        "quantity": item.quantity,
        "line_total": str(item.line_total),
        "cart_count": cart.total_items,
        "subtotal": str(cart.subtotal),
    })


@require_POST
def cart_remove(request, item_id):
    cart = get_cart(request, create=False)
    item = get_object_or_404(CartItem, pk=item_id, cart=cart)
    item.delete()

    return JsonResponse({
        "success": True,
        "cart_count": cart.total_items,
        "subtotal": str(cart.subtotal),
    })


@never_cache
def cart_drawer_partial(request):
    cart = get_cart(request, create=False)
    items = cart.items.select_related(
        "product_variant__product", "product_variant__size",
        "product_variant__color", "collection",
    ) if cart else []
    return render(request, "partials/cart_drawer_content.html", {
        "nav_cart_items": items,
        "nav_cart_count": cart.total_items if cart else 0,
        "nav_cart_subtotal": cart.subtotal if cart else 0,
    })