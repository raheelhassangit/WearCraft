from django.contrib import admin
from .models import LookbookEdition, LookbookPhoto


class LookbookPhotoInline(admin.TabularInline):
    model = LookbookPhoto
    extra = 3
    fields = ("image", "caption", "display_order")


@admin.register(LookbookEdition)
class LookbookEditionAdmin(admin.ModelAdmin):
    list_display = ("name", "is_active", "display_order")
    list_editable = ("is_active", "display_order")
    prepopulated_fields = {"slug": ("name",)}
    inlines = [LookbookPhotoInline]