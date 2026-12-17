from collections import defaultdict
from decimal import Decimal
from django.contrib.auth import get_user_model
from django.db.models import Count, Sum
from drf_spectacular.utils import extend_schema
from rest_framework import permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.permissions import IsAdminRole
from apps.ai_assistant.models import ChatMessage, ChatSession
from apps.crops.models import Crop, CropActivity
from apps.disease_detection.models import DiseasePrediction
from apps.farms.models import Farm
from apps.finance.models import FinancialTransaction
from apps.irrigation.models import IoTDevice
from apps.knowledge_base.models import KnowledgeDocument
from apps.recommendations.models import CropRecommendationLog, FertilizerRecommendationLog
from apps.soil.models import SoilRecord
from apps.soil.services import evaluate_soil_health

User = get_user_model()


class FarmerDashboardView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(responses={200: dict})
    def get(self, request):
        user = request.user
        farms = Farm.objects.filter(user=user)
        crops = Crop.objects.filter(user=user).select_related("farm")
        soil_qs = SoilRecord.objects.filter(user=user)
        latest_soil = soil_qs.first()

        # Crop growth stage counts
        stage_counts = list(
            crops.values("growth_stage").annotate(count=Count("id")).order_by("growth_stage")
        )

        # Recent activities
        activities = list(
            CropActivity.objects.filter(crop__user=user)
            .select_related("crop", "crop__farm")
            .order_by("-activity_date", "-created_at")[:8]
        )
        recent_activities = [
            {
                "id": a.id,
                "crop_name": a.crop.name,
                "farm_name": a.crop.farm.name,
                "activity_type": a.activity_type,
                "description": a.description,
                "activity_date": a.activity_date,
            }
            for a in activities
        ]

        # Financial chart series
        tx_qs = FinancialTransaction.objects.filter(user=user)
        total_expenses = tx_qs.filter(transaction_type="expense").aggregate(s=Sum("amount"))["s"] or Decimal("0")
        total_income = tx_qs.filter(transaction_type="income").aggregate(s=Sum("amount"))["s"] or Decimal("0")
        monthly = defaultdict(lambda: {"month": "", "income": 0.0, "expenses": 0.0})
        for tx in tx_qs.order_by("transaction_date"):
            key = tx.transaction_date.strftime("%Y-%m")
            monthly[key]["month"] = key
            if tx.transaction_type == "income":
                monthly[key]["income"] += float(tx.amount)
            else:
                monthly[key]["expenses"] += float(tx.amount)

        # Latest AI recommendations
        latest_crop_recs = [
            {
                "id": r.id,
                "top_crop": r.top_crop,
                "confidence_pct": r.confidence_pct,
                "season": r.season,
                "created_at": r.created_at,
            }
            for r in CropRecommendationLog.objects.filter(user=user)[:4]
        ]

        total_area = farms.aggregate(s=Sum("area_acres"))["s"] or Decimal("0")

        return Response(
            {
                "totals": {
                    "total_farms": farms.count(),
                    "total_area_acres": float(total_area),
                    "total_crops": crops.count(),
                    "active_crops": crops.exclude(growth_stage="harvested").count(),
                    "iot_devices": IoTDevice.objects.filter(user=user).count(),
                    "total_expenses": float(total_expenses),
                    "total_income": float(total_income),
                    "net_profit_loss": float(total_income - total_expenses),
                },
                "soil_health": {
                    "records_count": soil_qs.count(),
                    "latest_record": {
                        "label": latest_soil.label,
                        "nitrogen": latest_soil.nitrogen,
                        "phosphorus": latest_soil.phosphorus,
                        "potassium": latest_soil.potassium,
                        "ph": latest_soil.ph,
                        "recorded_at": latest_soil.recorded_at,
                    }
                    if latest_soil
                    else None,
                    "indicators": evaluate_soil_health(latest_soil) if latest_soil else None,
                },
                "crop_growth_status": stage_counts,
                "recent_activities": recent_activities,
                "finance_chart": list(monthly.values()),
                "ai_recommendations": latest_crop_recs,
                "default_location": user.location or (farms.first().location if farms.exists() else "Hyderabad"),
            }
        )


class AdminDashboardView(APIView):
    permission_classes = [IsAdminRole]

    @extend_schema(responses={200: dict})
    def get(self, request):
        total_users = User.objects.count()
        total_farmers = User.objects.filter(role="farmer").count()
        total_admins = User.objects.filter(role="admin").count()
        total_farms = Farm.objects.count()
        total_crops = Crop.objects.count()

        ai_usage = {
            "crop_recommendations": CropRecommendationLog.objects.count(),
            "fertilizer_queries": FertilizerRecommendationLog.objects.count(),
            "disease_detections": DiseasePrediction.objects.count(),
            "assistant_sessions": ChatSession.objects.count(),
            "assistant_messages": ChatMessage.objects.count(),
            "rag_documents": KnowledgeDocument.objects.count(),
        }

        recent_diseases = [
            {
                "id": d.id,
                "username": d.user.username,
                "crop_label": d.crop_label or "Unspecified",
                "predicted_condition": d.predicted_condition,
                "is_trained_model": d.is_trained_model,
                "model_status": d.model_status,
                "created_at": d.created_at,
            }
            for d in DiseasePrediction.objects.select_related("user")[:10]
        ]

        crops_by_name = list(
            Crop.objects.values("name").annotate(count=Count("id")).order_by("-count")[:8]
        )

        all_farms = [
            {
                "id": f.id,
                "name": f.name,
                "owner": f.user.username,
                "location": f.location,
                "area_acres": float(f.area_acres),
                "soil_type": f.soil_type,
                "crops_count": f.crops.count(),
            }
            for f in Farm.objects.select_related("user").prefetch_related("crops")[:25]
        ]

        return Response(
            {
                "system_totals": {
                    "total_users": total_users,
                    "total_farmers": total_farmers,
                    "total_admins": total_admins,
                    "total_farms": total_farms,
                    "total_crops": total_crops,
                    "total_iot_devices": IoTDevice.objects.count(),
                },
                "ai_usage": ai_usage,
                "ai_usage_chart": [
                    {"module": "Crop ML", "count": ai_usage["crop_recommendations"]},
                    {"module": "Fertilizer", "count": ai_usage["fertilizer_queries"]},
                    {"module": "Leaf Vision", "count": ai_usage["disease_detections"]},
                    {"module": "LLM Chat", "count": ai_usage["assistant_messages"]},
                    {"module": "RAG Docs", "count": ai_usage["rag_documents"]},
                ],
                "crops_distribution": crops_by_name,
                "recent_disease_activity": recent_diseases,
                "farms_overview": all_farms,
            }
        )
