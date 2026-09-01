from django.shortcuts import render, get_object_or_404
from .models import Category
# Create your views here.

def category_detail(request, slug):
    category = get_object_or_404(Category, slug=slug, is_active=True)
    products = category.products.filter(is_active=True).prefetch_related("images")

    context = {
        "category": category,
        "products": products,
    }
    return render(request, "catalog/category_detail.html", context)

import json
from django.shortcuts import render, get_object_or_404
from .models import Category, Product


def category_detail(request, slug):
    category = get_object_or_404(Category, slug=slug, is_active=True)
    products = category.products.filter(is_active=True).prefetch_related("images")

    context = {
        "category": category,
        "products": products,
    }
    return render(request, "catalog/category_detail.html", context)


def product_detail(request, category_slug, product_slug):
    product = get_object_or_404(
        Product.objects.select_related("category").prefetch_related(
            "images", "variants__size", "variants__color"
        ),
        slug=product_slug,
        category__slug=category_slug,
        is_active=True,
    )

    variants = product.variants.filter(is_active=True)

    sizes = sorted(
        {v.size for v in variants}, key=lambda s: s.display_order
    )
    colors = sorted(
        {v.color for v in variants}, key=lambda c: c.name
    )
    # size_id-color_id -> {stock, price, variant_id} for the frontend to look up on selection
    variant_map = {
        f"{v.size_id}-{v.color_id}": {
            "variant_id": v.id,
            "stock": v.stock,
            "price": str(v.price),
        }
        for v in variants
    }

    context = {
        "product": product,
        "sizes": sizes,
        "colors": colors,
        "variant_map": variant_map,
    }
    return render(request, "catalog/product_detail.html", context)

def shop_all(request):
    categories = (
        Category.objects.filter(is_active=True)
        .prefetch_related("products__images")
    )
    # Only pass categories that actually have active products, so we don't render empty sections
    sections = [
        {"category": cat, "products": cat.products.filter(is_active=True)}
        for cat in categories
        if cat.products.filter(is_active=True).exists()
    ]

    context = {"sections": sections}
    return render(request, "catalog/shop_all.html", context)