from django.db import models
from django.utils.text import slugify


class LookbookEdition(models.Model):
    name = models.CharField(max_length=150, help_text="e.g. 'Fall/Winter 2026'")
    slug = models.SlugField(max_length=170, unique=True, blank=True)
    tagline = models.CharField(max_length=200, blank=True, help_text="Short editorial line, e.g. 'Shadows and street light.'")
    description = models.TextField(blank=True)
    cover_image = models.ImageField(upload_to="lookbook/covers/", blank=True, null=True)
    is_active = models.BooleanField(default=True)
    display_order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["display_order", "-created_at"]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class LookbookPhoto(models.Model):
    edition = models.ForeignKey(
        LookbookEdition, on_delete=models.CASCADE, related_name="photos"
    )
    image = models.ImageField(upload_to="lookbook/photos/%Y/%m/")
    caption = models.CharField(max_length=200, blank=True)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["display_order"]

    def __str__(self):
        return f"{self.edition.name} — photo {self.display_order}"