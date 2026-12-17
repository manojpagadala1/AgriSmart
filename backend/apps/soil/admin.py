from django.contrib import admin
from .models import SoilRecord


@admin.register(SoilRecord)
class SoilRecordAdmin(admin.ModelAdmin):
    list_display = ("label", "farm", "user", "nitrogen", "phosphorus", "potassium", "ph", "recorded_at")
    list_filter = ("recorded_at",)
