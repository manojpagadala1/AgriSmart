"""
Seeds local development sample data for testing AgriSmart AI.
Creates a sample farmer user, an admin user, sample farms, crops, soil tests,
IoT devices, financial transactions, and loads historical reference market prices.
"""
from datetime import date, timedelta
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from apps.crops.models import Crop, CropActivity
from apps.farms.models import Farm
from apps.finance.models import FinancialTransaction
from apps.irrigation.models import IoTDevice, SensorReading
from apps.market_prices.services import ensure_reference_prices_loaded
from apps.soil.models import SoilRecord

User = get_user_model()


class Command(BaseCommand):
    help = "Seed realistic sample data for local development and testing."

    def handle(self, *args, **options):
        farmer, created_f = User.objects.get_or_create(
            username="farmer_ravi",
            defaults={
                "email": "ravi.farmer@agrismart.local",
                "first_name": "Ravi",
                "last_name": "Kumar",
                "role": User.Role.FARMER,
                "location": "Guntur, Andhra Pradesh",
                "phone_number": "+91-9876543210",
                "preferred_language": "en",
            },
        )
        if created_f:
            farmer.set_password("Farmer@1234")
            farmer.save()

        admin_user, created_a = User.objects.get_or_create(
            username="admin_agri",
            defaults={
                "email": "admin@agrismart.local",
                "first_name": "System",
                "last_name": "Admin",
                "role": User.Role.ADMIN,
                "is_staff": True,
                "is_superuser": True,
                "location": "Hyderabad, Telangana",
            },
        )
        if created_a:
            admin_user.set_password("Admin@1234")
            admin_user.save()

        if not Farm.objects.filter(user=farmer).exists():
            f1 = Farm.objects.create(
                user=farmer,
                name="Krishna Delta Paddy Block",
                location="Guntur, Andhra Pradesh",
                latitude=16.3067,
                longitude=80.4365,
                area_acres=6.5,
                soil_type=Farm.SoilType.ALLUVIAL,
                irrigation_method="Canal + Drip",
                notes="Primary Kharif paddy and Rabi pulse plot.",
            )
            f2 = Farm.objects.create(
                user=farmer,
                name="Red Soil Chilli & Cotton Plot",
                location="Warangal, Telangana",
                latitude=17.9689,
                longitude=79.5941,
                area_acres=4.0,
                soil_type=Farm.SoilType.BLACK,
                irrigation_method="Drip Irrigation",
                notes="Black cotton soil with drip lateral lines.",
            )

            today = date.today()
            c1 = Crop.objects.create(
                user=farmer,
                farm=f1,
                name="Rice (Sona Masuri)",
                variety="BPT 5204",
                season=Crop.Season.KHARIF,
                growth_stage=Crop.GrowthStage.FLOWERING,
                area_allocated_acres=5.5,
                planting_date=today - timedelta(days=68),
                expected_harvest_date=today + timedelta(days=52),
                estimated_yield_kg=12500,
                notes="Following AWD irrigation schedule.",
            )
            c2 = Crop.objects.create(
                user=farmer,
                farm=f2,
                name="Cotton",
                variety="BG-II Hybrid",
                season=Crop.Season.KHARIF,
                growth_stage=Crop.GrowthStage.VEGETATIVE,
                area_allocated_acres=4.0,
                planting_date=today - timedelta(days=42),
                expected_harvest_date=today + timedelta(days=110),
                estimated_yield_kg=4200,
            )

            CropActivity.objects.create(
                crop=c1,
                activity_type="Transplanting",
                description="Transplanted 25-day nursery seedlings at 20x15 cm spacing.",
                activity_date=today - timedelta(days=68),
            )
            CropActivity.objects.create(
                crop=c1,
                activity_type="Top Dressing",
                description="Applied split nitrogen management at panicle initiation.",
                activity_date=today - timedelta(days=14),
            )
            CropActivity.objects.create(
                crop=c2,
                activity_type="IPM Scouting",
                description="Installed pheromone traps and inspected leaf undersides.",
                activity_date=today - timedelta(days=5),
            )

            SoilRecord.objects.create(
                user=farmer,
                farm=f1,
                label="Krishna Block Pre-Kharif Lab Test",
                nitrogen=84.0,
                phosphorus=48.0,
                potassium=42.0,
                ph=6.6,
                temperature=26.5,
                humidity=78.0,
                rainfall=210.0,
                organic_carbon_pct=0.68,
            )
            SoilRecord.objects.create(
                user=farmer,
                farm=f2,
                label="Warangal Black Soil Sample",
                nitrogen=108.0,
                phosphorus=44.0,
                potassium=24.0,
                ph=7.4,
                temperature=28.0,
                humidity=66.0,
                rainfall=95.0,
                organic_carbon_pct=0.55,
            )

            dev = IoTDevice.objects.create(
                user=farmer,
                farm=f2,
                device_code="ESP32-WGL-01",
                name="Warangal Drip Zone A (ESP32)",
                hardware_type=IoTDevice.HardwareType.ESP32,
                mqtt_topic="agrismart/sensors/ESP32-WGL-01",
                moisture_threshold_min=34.0,
                moisture_threshold_max=64.0,
            )
            SensorReading.objects.create(
                device=dev,
                soil_moisture_pct=41.2,
                temperature_c=29.4,
                humidity_pct=62.5,
                is_simulated=True,
            )

            FinancialTransaction.objects.bulk_create(
                [
                    FinancialTransaction(
                        user=farmer,
                        farm=f1,
                        crop=c1,
                        transaction_type="expense",
                        category="seeds",
                        title="BPT 5204 Certified Paddy Seed",
                        amount=6800,
                        transaction_date=today - timedelta(days=80),
                    ),
                    FinancialTransaction(
                        user=farmer,
                        farm=f1,
                        crop=c1,
                        transaction_type="expense",
                        category="fertilizer",
                        title="Basal & Compost Inputs",
                        amount=11400,
                        transaction_date=today - timedelta(days=60),
                    ),
                    FinancialTransaction(
                        user=farmer,
                        farm=f2,
                        crop=c2,
                        transaction_type="expense",
                        category="labor",
                        title="Weeding & Inter-cultivation",
                        amount=8500,
                        transaction_date=today - timedelta(days=25),
                    ),
                    FinancialTransaction(
                        user=farmer,
                        farm=f1,
                        transaction_type="income",
                        category="crop_sale",
                        title="Previous Rabi Pulse Harvest Sale",
                        amount=48500,
                        transaction_date=today - timedelta(days=45),
                    ),
                    FinancialTransaction(
                        user=farmer,
                        farm=f2,
                        transaction_type="income",
                        category="subsidy",
                        title="Drip Irrigation Micro-Subsidy",
                        amount=15000,
                        transaction_date=today - timedelta(days=15),
                    ),
                ]
            )

        prices_added = ensure_reference_prices_loaded()
        self.stdout.write(
            self.style.SUCCESS(
                f"Seed complete! Farmer: farmer_ravi / Farmer@1234 | Admin: admin_agri / Admin@1234 | Market prices loaded: {prices_added}"
            )
        )
