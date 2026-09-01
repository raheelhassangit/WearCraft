from django.db import models
from django.core.validators import FileExtensionValidator
from catalog.models import Product, ProductVariant


class CustomizationRequest(models.Model):
    STATUS_PENDING = "pending"
    STATUS_REVIEWED = "reviewed"
    STATUS_QUOTED = "quoted"
    STATUS_CLOSED = "closed"
    STATUS_CHOICES = [
        (STATUS_PENDING, "Pending Review"),
        (STATUS_REVIEWED, "Reviewed"),
        (STATUS_QUOTED, "Quoted"),
        (STATUS_CLOSED, "Closed"),
    ]

    product = models.ForeignKey(
        Product, on_delete=models.CASCADE, related_name="customization_requests"
    )
    variant = models.ForeignKey(
        ProductVariant,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        help_text="Selected size/color, if applicable",
    )

    custom_text = models.CharField(
        max_length=200, blank=True, help_text="Text the customer wants printed/embroidered"
    )
    design_file = models.FileField(
        upload_to="customization_uploads/%Y/%m/",
        blank=True,
        null=True,
        validators=[FileExtensionValidator(["png", "jpg", "jpeg", "svg", "pdf"])],
        help_text="Uploaded design/artwork",
    )
    notes = models.TextField(blank=True, help_text="Additional instructions from the customer")

    customer_name = models.CharField(max_length=150)
    customer_email = models.EmailField()
    customer_phone = models.CharField(max_length=30, blank=True)

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Customization request — {self.product.name} ({self.customer_name})"