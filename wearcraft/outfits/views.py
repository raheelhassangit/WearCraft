from django.shortcuts import render, get_object_or_404
from .models import Collection


def collection_list(request):
    collections = Collection.objects.filter(is_active=True).prefetch_related(
        "items__product__images"
    )
    return render(request, "collections/collection_list.html", {"collections": collections})


def collection_detail(request, slug):
    collection = get_object_or_404(
        Collection.objects.prefetch_related("items__product__images", "items__product__category"),
        slug=slug,
        is_active=True,
    )
    return render(request, "collections/collection_detail.html", {"collection": collection})