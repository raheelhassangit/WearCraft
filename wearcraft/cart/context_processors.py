from .utils import get_cart


def cart_data(request):
    """
    Makes cart state available in every template (navbar badge + drawer)
    without every view needing to fetch it manually.
    """
    cart = get_cart(request, create=False)
    if cart:
        items = cart.items.select_related(
            "product_variant__product", "product_variant__size",
            "product_variant__color", "collection",
        )
        return {
            "nav_cart_items": items,
            "nav_cart_count": cart.total_items,
            "nav_cart_subtotal": cart.subtotal,
        }
    return {"nav_cart_items": [], "nav_cart_count": 0, "nav_cart_subtotal": 0}