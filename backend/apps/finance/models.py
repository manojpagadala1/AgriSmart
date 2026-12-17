from decimal import Decimal
from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from apps.crops.models import Crop
from apps.farms.models import Farm


class FinancialTransaction(models.Model):
    """Tracks farming expenses and crop sales/revenue."""

    class TxType(models.TextChoices):
        EXPENSE = "expense", "Expense"
        INCOME = "income", "Income"

    class Category(models.TextChoices):
        SEEDS = "seeds", "Seeds & Saplings"
        FERTILIZER = "fertilizer", "Fertilizers & Nutrients"
        PESTICIDES = "pesticides", "Crop Protection"
        LABOR = "labor", "Labor"
        IRRIGATION = "irrigation", "Irrigation & Power"
        EQUIPMENT = "equipment", "Equipment & Fuel"
        CROP_SALE = "crop_sale", "Crop Sale"
        SUBSIDY = "subsidy", "Subsidy / Grant"
        OTHER = "other", "Other"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="financial_transactions"
    )
    farm = models.ForeignKey(
        Farm, on_delete=models.SET_NULL, null=True, blank=True, related_name="transactions"
    )
    crop = models.ForeignKey(
        Crop, on_delete=models.SET_NULL, null=True, blank=True, related_name="transactions"
    )
    transaction_type = models.CharField(max_length=20, choices=TxType.choices)
    category = models.CharField(max_length=30, choices=Category.choices, default=Category.OTHER)
    title = models.CharField(max_length=150)
    amount = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))])
    transaction_date = models.DateField()
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-transaction_date", "-created_at"]

    def __str__(self) -> str:
        return f"{self.transaction_type.upper()}: {self.title} ({self.amount})"
