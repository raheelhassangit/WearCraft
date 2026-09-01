from django.urls import path
from . import views

app_name = "catalog"

urlpatterns = [
    path("", views.shop_all, name="shop_all"),
    path("<slug:slug>/", views.category_detail, name="category_detail"),
    path(
        "<slug:category_slug>/<slug:product_slug>/",
        views.product_detail,
        name="product_detail",
    ),
]