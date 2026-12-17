from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ("username", "email", "role", "location", "preferred_language", "is_active")
    list_filter = ("role", "preferred_language", "is_active")
    fieldsets = UserAdmin.fieldsets + (
        ("AgriSmart Profile", {"fields": ("role", "phone_number", "location", "preferred_language", "bio")}),
    )
