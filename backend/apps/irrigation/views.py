import random
from django.conf import settings
from django.utils import timezone
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from apps.accounts.permissions import IsOwnerOrAdmin
from .models import IoTDevice, IrrigationLog, SensorReading
from .serializers import IoTDeviceSerializer, SensorReadingSerializer


def _evaluate_auto_rules(device: IoTDevice, reading: SensorReading, user) -> str | None:
    """Evaluate automatic irrigation rules ONLY when explicit user authorization is active."""
    if not (device.auto_mode and device.auto_authorized):
        return None

    if reading.soil_moisture_pct < device.moisture_threshold_min and not device.irrigation_active:
        device.irrigation_active = True
        device.save(update_fields=["irrigation_active"])
        IrrigationLog.objects.create(
            device=device,
            action="ON",
            trigger_source="auto_rule_authorized",
            authorized_by=user,
            reason=(
                f"Soil moisture {reading.soil_moisture_pct:.1f}% dropped below "
                f"authorized threshold {device.moisture_threshold_min:.1f}%."
            ),
        )
        return "Auto rule activated irrigation (user pre-authorized)."

    if reading.soil_moisture_pct >= device.moisture_threshold_max and device.irrigation_active:
        device.irrigation_active = False
        device.save(update_fields=["irrigation_active"])
        IrrigationLog.objects.create(
            device=device,
            action="OFF",
            trigger_source="auto_rule_authorized",
            authorized_by=user,
            reason=(
                f"Soil moisture {reading.soil_moisture_pct:.1f}% reached target "
                f"{device.moisture_threshold_max:.1f}%."
            ),
        )
        return "Auto rule stopped irrigation after reaching target moisture."
    return None


class IoTDeviceViewSet(viewsets.ModelViewSet):
    queryset = IoTDevice.objects.all()
    serializer_class = IoTDeviceSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrAdmin]

    def get_queryset(self):
        user = self.request.user
        qs = IoTDevice.objects.select_related("farm", "user").prefetch_related(
            "readings", "irrigation_logs"
        )
        if not user.is_admin_role:
            qs = qs.filter(user=user)
        return qs

    def perform_create(self, serializer):
        prefix = settings.AI_CONFIG.get("MQTT_TOPIC_PREFIX", "agrismart/sensors")
        code = serializer.validated_data["device_code"]
        topic = serializer.validated_data.get("mqtt_topic") or f"{prefix}/{code}"
        serializer.save(user=self.request.user, mqtt_topic=topic)

    @action(detail=True, methods=["post"], url_path="simulate-reading")
    def simulate_reading(self, request, pk=None):
        """Generate a simulated sensor telemetry packet for prototype testing."""
        device = self.get_object()
        last = device.readings.first()
        base_m = last.soil_moisture_pct if last else 38.0
        delta = 4.5 if device.irrigation_active else -2.2
        moisture = round(max(10.0, min(90.0, base_m + delta + random.uniform(-1.5, 1.5))), 1)
        temp = round(random.uniform(24.0, 35.0), 1)
        humidity = round(random.uniform(45.0, 82.0), 1)

        reading = SensorReading.objects.create(
            device=device,
            soil_moisture_pct=moisture,
            temperature_c=temp,
            humidity_pct=humidity,
            is_simulated=True,
        )
        rule_note = _evaluate_auto_rules(device, reading, request.user)
        return Response(
            {
                "reading": SensorReadingSerializer(reading).data,
                "irrigation_active": device.irrigation_active,
                "rule_note": rule_note,
                "mqtt_preview_topic": device.mqtt_topic,
            },
            status=status.HTTP_201_CREATED,
        )

    @action(detail=True, methods=["post"], url_path="ingest")
    def ingest_reading(self, request, pk=None):
        """Ingest real telemetry from an ESP32/Arduino HTTP client or MQTT bridge."""
        device = self.get_object()
        data = {
            "device": device.id,
            "soil_moisture_pct": request.data.get("soil_moisture_pct"),
            "temperature_c": request.data.get("temperature_c"),
            "humidity_pct": request.data.get("humidity_pct"),
            "is_simulated": bool(request.data.get("is_simulated", False)),
        }
        serializer = SensorReadingSerializer(data=data)
        serializer.is_valid(raise_exception=True)
        reading = serializer.save()
        rule_note = _evaluate_auto_rules(device, reading, request.user)
        return Response(
            {
                "reading": serializer.data,
                "irrigation_active": device.irrigation_active,
                "rule_note": rule_note,
            },
            status=status.HTTP_201_CREATED,
        )

    @action(detail=True, methods=["post"], url_path="control")
    def control(self, request, pk=None):
        """Toggle manual irrigation or auto-rule authorization; requires explicit user confirmation."""
        device = self.get_object()
        explicit_auth = request.data.get("explicit_user_authorization") is True
        if not explicit_auth:
            return Response(
                {
                    "detail": (
                        "Safety interlock: explicit_user_authorization=true is required before "
                        "activating or modifying physical irrigation hardware."
                    )
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        action_type = request.data.get("action")  # ON | OFF | SET_AUTO
        if action_type in ("ON", "OFF"):
            new_state = action_type == "ON"
            device.irrigation_active = new_state
            device.last_authorized_by = request.user
            device.last_authorized_at = timezone.now()
            device.save(update_fields=["irrigation_active", "last_authorized_by", "last_authorized_at"])
            IrrigationLog.objects.create(
                device=device,
                action=action_type,
                trigger_source="manual_user",
                authorized_by=request.user,
                reason=request.data.get("reason") or f"Manual {action_type} explicitly authorized by {request.user.username}.",
            )
            return Response(
                {
                    "message": f"Irrigation turned {action_type} with explicit user authorization.",
                    "device": IoTDeviceSerializer(device).data,
                }
            )

        if action_type == "SET_AUTO":
            auto_mode = bool(request.data.get("auto_mode", False))
            device.auto_mode = auto_mode
            device.auto_authorized = auto_mode
            device.last_authorized_by = request.user
            device.last_authorized_at = timezone.now()
            device.save(update_fields=["auto_mode", "auto_authorized", "last_authorized_by", "last_authorized_at"])
            return Response(
                {
                    "message": f"Automatic irrigation rules {'enabled and authorized' if auto_mode else 'disabled'}.",
                    "device": IoTDeviceSerializer(device).data,
                }
            )

        return Response(
            {"detail": "Invalid action. Choose 'ON', 'OFF', or 'SET_AUTO'."},
            status=status.HTTP_400_BAD_REQUEST,
        )
