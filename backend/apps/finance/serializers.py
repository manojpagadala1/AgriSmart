from rest_framework import serializers
from .models import FinancialTransaction


class FinancialTransactionSerializer(serializers.ModelSerializer):
    farm_name = serializers.CharField(source="farm.name", read_only=True, default=None)
    crop_name = serializers.CharField(source="crop.name", read_only=True, default=None)

    class Meta:
        model = FinancialTransaction
        fields = (
            "id",
            "user",
            "farm",
            "farm_name",
            "crop",
            "crop_name",
            "transaction_type",
            "category",
            "title",
            "amount",
            "transaction_date",
            "notes",
            "created_at",
        )
        read_only_fields = ("id", "user", "farm_name", "crop_name", "created_at")

    def validate_farm(self, farm):
        request = self.context.get("request")
        if farm and request and not request.user.is_admin_role and farm.user_id != request.user.id:
            raise serializers.ValidationError("You can only link transactions to your own farms.")
        return farm

    def validate_crop(self, crop):
        request = self.context.get("request")
        if crop and request and not request.user.is_admin_role and crop.user_id != request.user.id:
            raise serializers.ValidationError("You can only link transactions to your own crops.")
        return crop
