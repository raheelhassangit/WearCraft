from django import forms
from .models import CustomizationRequest


class CustomizationRequestForm(forms.ModelForm):
    class Meta:
        model = CustomizationRequest
        fields = [
            "variant",
            "custom_text",
            "design_file",
            "notes",
            "customer_name",
            "customer_email",
            "customer_phone",
        ]
        widgets = {
            "notes": forms.Textarea(attrs={"rows": 4}),
        }

    def __init__(self, *args, product=None, **kwargs):
        super().__init__(*args, **kwargs)
        if product is not None:
            self.fields["variant"].queryset = product.variants.filter(is_active=True)
        self.fields["variant"].required = False