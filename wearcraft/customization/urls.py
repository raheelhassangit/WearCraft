from django.urls import path
from . import views

app_name = "customization"

urlpatterns = [
    path("", views.customize_list, name="list"),
    path("<slug:product_slug>/", views.customize_request, name="request"),
]