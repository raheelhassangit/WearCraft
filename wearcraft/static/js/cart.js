(function (window) {
    function getCookie(name) {
        const match = document.cookie.match(new RegExp('(^| )' + name + '=([^;]+)'));
        return match ? decodeURIComponent(match[2]) : null;
    }

    const csrftoken = getCookie('csrftoken');

    function post(url, data) {
        const formData = new FormData();
        Object.keys(data).forEach(key => formData.append(key, data[key]));
        return fetch(url, {
            method: 'POST',
            headers: { 'X-CSRFToken': csrftoken },
            body: formData,
        }).then(function (res) {
            if (!res.ok) {
                throw new Error('Request failed with status ' + res.status);
            }
            return res.json();
        });
    }

    function refreshDrawer() {
        return fetch('/cart/drawer/', { cache: 'no-store' })
            .then(res => res.text())
            .then(html => {
                const container = document.getElementById('cart-drawer-content');
                if (container) container.innerHTML = html;
            });
    }

    function updateBadge(count) {
        const badge = document.getElementById('cart-badge');
        if (!badge) return;
        badge.textContent = count;
        badge.classList.toggle('hidden', count === 0);
    }

    function openDrawer() {
        const drawer = document.getElementById('cart-drawer');
        const overlay = document.getElementById('cart-drawer-overlay');
        if (drawer) drawer.classList.remove('translate-x-full');
        if (overlay) overlay.classList.remove('hidden');
    }

    function closeDrawer() {
        const drawer = document.getElementById('cart-drawer');
        const overlay = document.getElementById('cart-drawer-overlay');
        if (drawer) drawer.classList.add('translate-x-full');
        if (overlay) overlay.classList.add('hidden');
    }

    function addVariant(variantId, quantity) {
        return post('/cart/add/', { variant_id: variantId, quantity: quantity || 1 })
            .then(function (data) {
                if (data.success) {
                    updateBadge(data.cart_count);
                    return refreshDrawer().then(openDrawer).then(function () { return data; });
                } else {
                    alert(data.error || 'Could not add item to cart.');
                }
                return data;
            });
    }

    function addBundle(collectionId) {
        return post('/cart/add-bundle/', { collection_id: collectionId })
            .then(function (data) {
                if (data.success) {
                    updateBadge(data.cart_count);
                    return refreshDrawer().then(openDrawer).then(function () { return data; });
                } else {
                    alert(data.error || 'Could not add bundle to cart.');
                }
                return data;
            });
    }

    function updateQuantity(itemId, quantity) {
        return post('/cart/update/' + itemId + '/', { quantity: quantity })
            .then(function (data) {
                if (data.cart_count !== undefined) updateBadge(data.cart_count);
                return data;
            });
    }

    function removeItem(itemId) {
        return post('/cart/remove/' + itemId + '/', {})
            .then(function (data) {
                if (data.cart_count !== undefined) updateBadge(data.cart_count);
                return data;
            });
    }

    window.WearCraftCart = {
        addVariant: addVariant,
        addBundle: addBundle,
        updateQuantity: updateQuantity,
        removeItem: removeItem,
        openDrawer: openDrawer,
        closeDrawer: closeDrawer,
        refreshDrawer: refreshDrawer,
    };

    // ===== Event delegation for dynamically-rendered cart controls =====
    // Attached once on `document`, so it keeps working even after the drawer's
    // inner HTML is replaced via innerHTML (which never executes embedded <script> tags).
    function setRowDisabled(row, disabled) {
        row.querySelectorAll('.cart-qty-btn, .cart-remove-btn').forEach(function (b) {
            b.disabled = disabled;
            b.classList.toggle('opacity-40', disabled);
            b.classList.toggle('cursor-not-allowed', disabled);
        });
    }

    document.addEventListener('click', function (e) {
        const qtyBtn = e.target.closest('.cart-qty-btn');
        if (qtyBtn && !qtyBtn.disabled) {
            const itemId = qtyBtn.dataset.itemId;
            const delta = parseInt(qtyBtn.dataset.delta, 10);
            // Start from the button's PARENT, not the button itself — the button
            // also carries a data-item-id attribute, so closest() on the button
            // would match itself instead of walking up to the row.
            const row = qtyBtn.parentElement.closest('[data-item-id]');
            const qtyEl = row.querySelector('.cart-qty-value');
            const currentQty = parseInt(qtyEl.textContent, 10);
            let requestedQty = currentQty + delta;
            if (requestedQty < 0) requestedQty = 0;

            setRowDisabled(row, true);
            const isInsideDrawer = !!qtyBtn.closest('#cart-drawer-content');

            updateQuantity(itemId, requestedQty).then(function (data) {
                if (!data.success && data.error) alert(data.error);

                if (isInsideDrawer) {
                    refreshDrawer();
                    return;
                }
                // Full cart page: patch the row in place using server truth
                if (data.quantity === 0) {
                    row.remove();
                } else {
                    qtyEl.textContent = data.quantity;
                    const lineTotalEl = row.querySelector('.cart-line-total');
                    if (lineTotalEl && data.line_total) lineTotalEl.textContent = 'Rs. ' + data.line_total;
                    setRowDisabled(row, false);
                }
                const subtotalEl = document.getElementById('cart-page-subtotal');
                if (subtotalEl && data.subtotal) subtotalEl.textContent = 'Rs. ' + data.subtotal;
                if (document.querySelectorAll('#cart-page-items [data-item-id]').length === 0) {
                    location.reload();
                }
            });
            return;
        }

        const removeBtn = e.target.closest('.cart-remove-btn');
        if (removeBtn && !removeBtn.disabled) {
            const itemId = removeBtn.dataset.itemId;
            const row = removeBtn.parentElement.closest('[data-item-id]');
            setRowDisabled(row, true);
            const isInsideDrawer = !!removeBtn.closest('#cart-drawer-content');

            removeItem(itemId).then(function (data) {
                if (isInsideDrawer) {
                    refreshDrawer();
                    return;
                }
                row.remove();
                const subtotalEl = document.getElementById('cart-page-subtotal');
                if (subtotalEl && data.subtotal) subtotalEl.textContent = 'Rs. ' + data.subtotal;
                if (document.querySelectorAll('#cart-page-items [data-item-id]').length === 0) {
                    location.reload();
                }
            });
            return;
        }
    });

    document.addEventListener('DOMContentLoaded', function () {
        var cartIconBtn = document.getElementById('cart-icon-btn');
        var closeBtn = document.getElementById('cart-drawer-close');
        var overlay = document.getElementById('cart-drawer-overlay');

        if (cartIconBtn) cartIconBtn.addEventListener('click', function (e) {
            e.preventDefault();
            refreshDrawer().then(openDrawer);
        });
        if (closeBtn) closeBtn.addEventListener('click', closeDrawer);
        if (overlay) overlay.addEventListener('click', closeDrawer);
    });
})(window);