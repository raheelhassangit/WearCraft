from django.db import models
from django.core.validators import MinValueValidator
from catalog.models import ProductVariant
from outfits.models import Collection


class Cart(models.Model):
    session_key = models.CharField(max_length=40, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Cart ({self.session_key})"

    @property
    def total_items(self):
        return sum(item.quantity for item in self.items.all())

    @property
    def subtotal(self):
        return sum(item.line_total for item in self.items.all())


class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name="items")
    product_variant = models.ForeignKey(
        ProductVariant, on_delete=models.CASCADE, null=True, blank=True
    )
    collection = models.ForeignKey(
        Collection, on_delete=models.CASCADE, null=True, blank=True
    )
    quantity = models.PositiveIntegerField(default=1, validators=[MinValueValidator(1)])
    unit_price = models.DecimalField(
        max_digits=10, decimal_places=2,
        help_text="Price snapshot at the time the item was added",
    )
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=(
                    models.Q(product_variant__isnull=False, collection__isnull=True)
                    | models.Q(product_variant__isnull=True, collection__isnull=False)
                ),
                name="cartitem_exactly_one_of_variant_or_collection",
            ),
            models.UniqueConstraint(
                fields=["cart", "product_variant"],
                condition=models.Q(product_variant__isnull=False),
                name="unique_cart_variant",
            ),
            models.UniqueConstraint(
                fields=["cart", "collection"],
                condition=models.Q(collection__isnull=False),
                name="unique_cart_collection",
            ),
        ]
        ordering = ["-added_at"]

    def __str__(self):
        return f"{self.display_name} x{self.quantity}"

    @property
    def display_name(self):
        if self.product_variant:
            return str(self.product_variant.product.name)
        return self.collection.name

    @property
    def display_meta(self):
        """Secondary line — size/color for products, item count for bundles."""
        if self.product_variant:
            return f"{self.product_variant.size} / {self.product_variant.color}"
        return f"{self.collection.items.count()} pieces bundled"

    @property
    def display_image(self):
        if self.product_variant:
            img = self.product_variant.product.primary_image
            return img.image.url if img else None
        return self.collection.hero_image.url if self.collection.hero_image else None

    @property
    def line_total(self):
        return self.unit_price * self.quantity