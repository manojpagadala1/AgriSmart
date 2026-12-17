from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from apps.farms.models import Farm


class IoTDevice(models.Model):
    """Represents an ESP32/Arduino smart irrigation controller node (simulated or real)."""

    class HardwareType(models.TextChoices):
        ESP32 = "ESP32", "ESP32 Wi-Fi/MQTT"
        ARDUINO = "Arduino", "Arduino + ESP8266/GSM"
        SIMULATED = "Simulated", "Virtual Software Node"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="iot_devices")
    farm = models.ForeignKey(Farm, on_delete=models.CASCADE, related_name="iot_devices")
    device_code = models.CharField(max_length=64, unique=True)
    name = models.CharField(max_length=120)
    hardware_type = models.CharField(
        max_length=30, choices=HardwareType.choices, default=HardwareType.SIMULATED
    )
    mqtt_topic = models.CharField(max_length=180, blank=True)
    irrigation_active = models.BooleanField(default=False)
    auto_mode = models.BooleanField(default=False)
    auto_authorized = models.BooleanField(
        default=False,
        help_text="Explicit user authorization is required before automatic rules can toggle irrigation.",
    )
    moisture_threshold_min = models.FloatField(
        default=32.0, validators=[MinValueValidator(5.0), MaxValueValidator(95.0)]
    )
    moisture_threshold_max = models.FloatField(
        default=65.0, validators=[MinValueValidator(10.0), MaxValueValidator(98.0)]
    )
    last_authorized_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="authorized_irrigations",
    )
    last_authorized_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.name} ({self.device_code})"


class SensorReading(models.Model):
    """Time-series telemetry from soil moisture, temperature, and humidity sensors."""

    device = models.ForeignKey(IoTDevice, on_delete=models.CASCADE, related_name="readings")
    soil_moisture_pct = models.FloatField(validators=[MinValueValidator(0.0), MaxValueValidator(100.0)])
    temperature_c = models.FloatField(validators=[MinValueValidator(-20.0), MaxValueValidator(70.0)])
    humidity_pct = models.FloatField(validators=[MinValueValidator(0.0), MaxValueValidator(100.0)])
    is_simulated = models.BooleanField(default=True)
    recorded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-recorded_at"]


class IrrigationLog(models.Model):
    """Audit trail for every manual or rule-based irrigation valve/pump state change."""

    device = models.ForeignKey(IoTDevice, on_delete=models.CASCADE, related_name="irrigation_logs")
    action = models.CharField(max_length=10, choices=[("ON", "Turned ON"), ("OFF", "Turned OFF")])
    trigger_source = models.CharField(max_length=40, default="manual_user")
    authorized_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    reason = models.CharField(max_length=255)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-timestamp"]
