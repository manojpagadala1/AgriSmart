from collections import defaultdict
from decimal import Decimal
from django.db.models import Sum
from rest_framework import permissions, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from apps.accounts.permissions import IsOwnerOrAdmin
from .models import FinancialTransaction
from .serializers import FinancialTransactionSerializer


class FinancialTransactionViewSet(viewsets.ModelViewSet):
    queryset = FinancialTransaction.objects.all()
    serializer_class = FinancialTransactionSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrAdmin]

    def get_queryset(self):
        user = self.request.user
        qs = FinancialTransaction.objects.select_related("farm", "crop", "user")
        if not user.is_admin_role:
            qs = qs.filter(user=user)
        tx_type = self.request.query_params.get("transaction_type")
        category = self.request.query_params.get("category")
        if tx_type:
            qs = qs.filter(transaction_type=tx_type)
        if category:
            qs = qs.filter(category=category)
        return qs

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=False, methods=["get"], url_path="summary")
    def summary(self, request):
        qs = self.get_queryset()
        total_expenses = qs.filter(transaction_type="expense").aggregate(s=Sum("amount"))["s"] or Decimal("0")
        total_revenue = qs.filter(transaction_type="income").aggregate(s=Sum("amount"))["s"] or Decimal("0")
        net_profit = total_revenue - total_expenses

        monthly_map = defaultdict(lambda: {"month": "", "income": 0.0, "expenses": 0.0, "profit": 0.0})
        for tx in qs.order_by("transaction_date"):
            month_key = tx.transaction_date.strftime("%Y-%m")
            monthly_map[month_key]["month"] = month_key
            amt = float(tx.amount)
            if tx.transaction_type == "income":
                monthly_map[month_key]["income"] += amt
            else:
                monthly_map[month_key]["expenses"] += amt
            monthly_map[month_key]["profit"] = (
                monthly_map[month_key]["income"] - monthly_map[month_key]["expenses"]
            )

        category_map = defaultdict(float)
        for tx in qs.filter(transaction_type="expense"):
            category_map[tx.get_category_display()] += float(tx.amount)

        return Response(
            {
                "total_expenses": float(total_expenses),
                "total_revenue": float(total_revenue),
                "net_profit_loss": float(net_profit),
                "is_profitable": net_profit >= 0,
                "monthly_analytics": list(monthly_map.values()),
                "expense_by_category": [
                    {"category": k, "amount": round(v, 2)} for k, v in category_map.items()
                ],
            }
        )
