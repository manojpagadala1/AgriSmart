from django.contrib import admin
from .models import Crop, CropActivity


@admin.register(Crop)
class CropAdmin(admin.ModelAdmin):
    list_display = ("name", "farm", "user", "season", "growth_stage", "planting_date")
    list_filter = ("growth_stage", "season")
    search_fields = ("name", "variety", "farm__name")


@admin.register(CropActivity)
class CropActivityAdmin(admin.ModelAdmin):
    list_display = ("crop", "activity_type", "activity_date")
