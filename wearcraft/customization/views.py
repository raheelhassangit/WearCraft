from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from catalog.models import Product
from .forms import CustomizationRequestForm


def customize_list(request):
    products = (
        Product.objects.filter(is_active=True, is_customizable=True)
        .select_related("category")
        .prefetch_related("images")
    )
    return render(request, "customization/customize_list.html", {"products": products})


def customize_request(request, product_slug):
    product = get_object_or_404(
        Product.objects.prefetch_related("images", "variants__size", "variants__color"),
        slug=product_slug,
        is_active=True,
        is_customizable=True,
    )

    if request.method == "POST":
        form = CustomizationRequestForm(request.POST, request.FILES, product=product)
        if form.is_valid():
            custom_request = form.save(commit=False)
            custom_request.product = product
            custom_request.save()
            messages.success(
                request,
                "Your customization request has been submitted! We'll reach out to you soon.",
            )
            return redirect("customization:request", product_slug=product.slug)
    else:
        form = CustomizationRequestForm(product=product)

    return render(
        request,
        "customization/customize_request.html",
        {"product": product, "form": form},
    )