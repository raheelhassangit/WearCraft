from .models import Cart


def get_cart(request, create=False):
    """
    Fetch the current session's cart. Returns None if no cart exists yet
    and create=False, so we don't create a DB row for every visitor —
    only once they actually add something.
    """
    session_key = request.session.session_key
    if not session_key:
        if not create:
            return None
        request.session.create()
        session_key = request.session.session_key

    if create:
        cart, _ = Cart.objects.get_or_create(session_key=session_key)
        return cart

    return Cart.objects.filter(session_key=session_key).first()