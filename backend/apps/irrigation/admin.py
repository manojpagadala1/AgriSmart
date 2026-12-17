from django.contrib import admin
from .models import IoTDevice, IrrigationLog, SensorReading


@admin.register(IoTDevice)
class IoTDeviceAdmin(admin.ModelAdmin):
    list_display = ("name", "device_code", "hardware_type", "irrigation_active", "auto_mode", "user")


@admin.register(SensorReading)
class SensorReadingAdmin(admin.ModelAdmin):
    list_display = ("device", "soil_moisture_pct", "temperature_c", "humidity_pct", "is_simulated", "recorded_at")


@admin.register(IrrigationLog)
class IrrigationLogAdmin(admin.ModelAdmin):
    list_display = ("device", "action", "trigger_source", "authorized_by", "timestamp")
