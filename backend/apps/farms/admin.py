from django.contrib import admin
from .models import Farm


@admin.register(Farm)
class FarmAdmin(admin.ModelAdmin):
    list_display = ("name", "user", "location", "area_acres", "soil_type", "created_at")
    list_filter = ("soil_type",)
    search_fields = ("name", "location", "user__username")
