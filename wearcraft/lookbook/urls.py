from django.urls import path
from . import views

app_name = "lookbook"

urlpatterns = [
    path("", views.edition_list, name="list"),
    path("<slug:slug>/", views.edition_detail, name="detail"),
]