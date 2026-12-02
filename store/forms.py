import re

from django import forms
from django.core.exceptions import ValidationError


class OrderForm(forms.Form):
    """Форма для оформления заказа."""

    first_name = forms.CharField(
        max_length=255,
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Имя"}),
    )
    last_name = forms.CharField(
        max_length=255,
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Фамилия"}),
    )
    middle_name = forms.CharField(
        max_length=255,
        required=False,
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Отчество"}),
    )
    address = forms.CharField(
        widget=forms.Textarea(
            attrs={"class": "form-control", "rows": 2, "placeholder": "Адрес доставки"}
        )
    )
    city = forms.CharField(
        max_length=255,
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Город"}),
    )
    postal_code = forms.CharField(
        max_length=20,
        required=False,
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Почтовый индекс"}),
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={"class": "form-control", "placeholder": "Email"})
    )
    phone = forms.CharField(
        max_length=32,
        required=False,
        widget=forms.TextInput(
            attrs={"class": "form-control", "placeholder": "Телефон"}
        ),
    )

    def clean_postal_code(self):
        """Валидация почтового индекса (6 цифр для РФ)."""
        code = self.cleaned_data.get("postal_code", "").strip()
        if code and not re.match(r"^\d{6}$", code):
            raise ValidationError("Почтовый индекс должен содержать 6 цифр.")
        return code
