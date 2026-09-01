from django.contrib import admin
from .models import Product, ProductImage, ProductVariant, Category, Color, Size


class ProductVariantInline(admin.TabularInline):
    model = ProductVariant
    extra = 3
    fields = ("size", "color", "sku", "stock", "price_override", "is_active")
    autocomplete_fields = ("size", "color")


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 2
    fields = ("image", "alt_text", "is_primary", "display_order")


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "base_price", "is_active", "is_featured", "is_customizable")
    list_filter = ("category", "is_active", "is_featured", "is_customizable")
    search_fields = ("name", "description")
    prepopulated_fields = {"slug": ("name",)}
    inlines = [ProductVariantInline, ProductImageInline]


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "is_active", "display_order")
    list_editable = ("is_active", "display_order")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Color)
class ColorAdmin(admin.ModelAdmin):
    list_display = ("name", "hex_code")
    search_fields = ("name",)


@admin.register(Size)
class SizeAdmin(admin.ModelAdmin):
    list_display = ("name", "display_order")
    list_editable = ("display_order",)
    ordering = ("display_order",)
    search_fields = ("name",)