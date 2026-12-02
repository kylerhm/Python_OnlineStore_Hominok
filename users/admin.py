from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from users.models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    """Кастомный админ-интерфейс для модели User с полями middle_name, phone, address."""

    list_display = UserAdmin.list_display + ("middle_name", "phone", "address")
    fieldsets = UserAdmin.fieldsets + (
        ("Дополнительная информация", {"fields": ("middle_name", "phone", "address")}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Дополнительная информация", {"fields": ("middle_name", "phone", "address")}),
    )
