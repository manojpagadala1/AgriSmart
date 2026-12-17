from rest_framework import serializers
from .models import IoTDevice, IrrigationLog, SensorReading


class SensorReadingSerializer(serializers.ModelSerializer):
    class Meta:
        model = SensorReading
        fields = (
            "id",
            "device",
            "soil_moisture_pct",
            "temperature_c",
            "humidity_pct",
            "is_simulated",
            "recorded_at",
        )
        read_only_fields = ("id", "recorded_at")


class IrrigationLogSerializer(serializers.ModelSerializer):
    authorized_by_username = serializers.CharField(
        source="authorized_by.username", read_only=True, default=None
    )

    class Meta:
        model = IrrigationLog
        fields = ("id", "device", "action", "trigger_source", "authorized_by_username", "reason", "timestamp")


class IoTDeviceSerializer(serializers.ModelSerializer):
    farm_name = serializers.CharField(source="farm.name", read_only=True)
    latest_reading = serializers.SerializerMethodField()
    recent_readings = serializers.SerializerMethodField()
    recent_logs = serializers.SerializerMethodField()

    class Meta:
        model = IoTDevice
        fields = (
            "id",
            "user",
            "farm",
            "farm_name",
            "device_code",
            "name",
            "hardware_type",
            "mqtt_topic",
            "irrigation_active",
            "auto_mode",
            "auto_authorized",
            "moisture_threshold_min",
            "moisture_threshold_max",
            "last_authorized_at",
            "created_at",
            "latest_reading",
            "recent_readings",
            "recent_logs",
        )
        read_only_fields = (
            "id",
            "user",
            "farm_name",
            "irrigation_active",
            "last_authorized_at",
            "created_at",
        )

    def get_latest_reading(self, obj) -> dict | None:
        latest = obj.readings.first()
        return SensorReadingSerializer(latest).data if latest else None

    def get_recent_readings(self, obj) -> list[dict]:
        return SensorReadingSerializer(obj.readings.all()[:20], many=True).data

    def get_recent_logs(self, obj) -> list[dict]:
        return IrrigationLogSerializer(obj.irrigation_logs.all()[:10], many=True).data

    def validate_farm(self, farm):
        request = self.context.get("request")
        if request and not request.user.is_admin_role and farm.user_id != request.user.id:
            raise serializers.ValidationError("You can only link IoT devices to your own farms.")
        return farm

    def validate(self, attrs):
        min_t = attrs.get("moisture_threshold_min", getattr(self.instance, "moisture_threshold_min", 32.0))
        max_t = attrs.get("moisture_threshold_max", getattr(self.instance, "moisture_threshold_max", 65.0))
        if min_t >= max_t:
            raise serializers.ValidationError(
                {"moisture_threshold_min": "Minimum moisture threshold must be lower than maximum threshold."}
            )
        return attrs
