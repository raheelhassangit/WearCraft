from django.contrib import admin
from .models import CustomizationRequest
# Register your models here.

@admin.register(CustomizationRequest)
class CustomizationRequestAdmin(admin.ModelAdmin):
    list_display = ("product", "customer_name", "customer_email", "status", "created_at")
    list_filter = ("status", "created_at")
    list_editable = ("status",)
    search_fields = ("customer_name", "customer_email", "product__name")
    readonly_fields = ("created_at", "updated_at")