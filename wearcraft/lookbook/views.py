from django.shortcuts import render, get_object_or_404
from .models import LookbookEdition


def edition_list(request):
    editions = LookbookEdition.objects.filter(is_active=True)
    return render(request, "lookbook/edition_list.html", {"editions": editions})


def edition_detail(request, slug):
    edition = get_object_or_404(
        LookbookEdition.objects.prefetch_related("photos"),
        slug=slug,
        is_active=True,
    )
    return render(request, "lookbook/edition_detail.html", {"edition": edition})