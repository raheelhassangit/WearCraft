from django.db import models
from django.utils.text import slugify
from django.core.validators import MinValueValidator
from catalog.models import Product


class Collection(models.Model):
    name = models.CharField(max_length=150)
    slug = models.SlugField(max_length=170, unique=True, blank=True)
    description = models.TextField(blank=True)
    hero_image = models.ImageField(upload_to="collections/", blank=True, null=True)
    bundle_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        help_text="Price for the full set purchased together",
    )
    is_active = models.BooleanField(default=True)
    display_order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    products = models.ManyToManyField(
        Product, through="CollectionItem", related_name="collections"
    )

    class Meta:
        ordering = ["display_order", "-created_at"]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    @property
    def individual_total(self):
        """Sum of each product's base price, for showing bundle savings."""
        return sum((item.product.base_price for item in self.items.select_related("product")), start=0)

    @property
    def savings(self):
        total = self.individual_total
        return total - self.bundle_price if total > self.bundle_price else 0


class CollectionItem(models.Model):
    collection = models.ForeignKey(
        Collection, on_delete=models.CASCADE, related_name="items"
    )
    product = models.ForeignKey(
        Product, on_delete=models.CASCADE, related_name="collection_items"
    )
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        unique_together = ("collection", "product")
        ordering = ["display_order"]

    def __str__(self):
        return f"{self.collection.name} — {self.product.name}"