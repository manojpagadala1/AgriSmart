"""End-to-end REST API integration tests for AgriSmart AI."""
import io
from datetime import date, timedelta
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image
from rest_framework import status
from rest_framework.test import APITestCase

User = get_user_model()


class AgriSmartEndToEndTests(APITestCase):
    def setUp(self):
        self.farmer_payload = {
            "username": "test_farmer",
            "email": "test_farmer@agrismart.local",
            "password": "StrongPassword@2026",
            "password_confirm": "StrongPassword@2026",
            "first_name": "Kiran",
            "last_name": "Reddy",
            "location": "Guntur, Andhra Pradesh",
            "preferred_language": "en",
        }
        reg_res = self.client.post("/api/auth/register/", self.farmer_payload, format="json")
        self.assertEqual(reg_res.status_code, status.HTTP_201_CREATED)
        self.farmer_token = reg_res.data["access"]

        self.admin_user = User.objects.create_user(
            username="test_admin",
            email="admin_test@agrismart.local",
            password="AdminPassword@2026",
            role="admin",
            is_staff=True,
        )
        admin_login = self.client.post(
            "/api/auth/login/",
            {"username": "test_admin", "password": "AdminPassword@2026"},
            format="json",
        )
        self.assertEqual(admin_login.status_code, status.HTTP_200_OK)
        self.admin_token = admin_login.data["access"]

    def _auth_farmer(self):
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {self.farmer_token}")

    def _auth_admin(self):
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {self.admin_token}")

    def test_farm_crop_soil_finance_irrigation_flow(self):
        self._auth_farmer()

        # 1. Create Farm
        farm_res = self.client.post(
            "/api/farms/",
            {
                "name": "East Canal Plot",
                "location": "Guntur, AP",
                "area_acres": 5.0,
                "soil_type": "Alluvial",
            },
            format="json",
        )
        self.assertEqual(farm_res.status_code, status.HTTP_201_CREATED)
        farm_id = farm_res.data["id"]

        # 2. Create Crop
        today = date.today()
        crop_res = self.client.post(
            "/api/crops/",
            {
                "farm": farm_id,
                "name": "Rice",
                "variety": "BPT-5204",
                "season": "Kharif",
                "growth_stage": "vegetative",
                "area_allocated_acres": 4.5,
                "planting_date": str(today - timedelta(days=20)),
                "expected_harvest_date": str(today + timedelta(days=90)),
            },
            format="json",
        )
        self.assertEqual(crop_res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(len(crop_res.data["activities"]), 1)

        # 3. Record Soil Test
        soil_res = self.client.post(
            "/api/soil/",
            {
                "farm": farm_id,
                "label": "Pre-Kharif Test",
                "nitrogen": 85,
                "phosphorus": 45,
                "potassium": 40,
                "ph": 6.5,
                "temperature": 25.0,
                "humidity": 82.0,
                "rainfall": 220.0,
            },
            format="json",
        )
        self.assertEqual(soil_res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(soil_res.data["health_indicators"]["health_score"], 100)

        # 4. Crop Recommendation ML & Fertilizer Guidance
        rec_res = self.client.post(
            "/api/recommendations/crop/",
            {
                "farm": farm_id,
                "nitrogen": 85,
                "phosphorus": 45,
                "potassium": 40,
                "temperature": 25.0,
                "humidity": 82.0,
                "ph": 6.5,
                "rainfall": 220.0,
                "location": "Guntur",
                "season": "Kharif",
            },
            format="json",
        )
        self.assertEqual(rec_res.status_code, status.HTTP_201_CREATED)
        self.assertTrue(rec_res.data["model_trained"])
        self.assertGreaterEqual(len(rec_res.data["recommendations"]), 1)

        fert_missing = self.client.post(
            "/api/recommendations/fertilizer/",
            {"crop_name": "Rice", "nitrogen": 40},
            format="json",
        )
        self.assertEqual(fert_missing.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(fert_missing.data["complete"])

        fert_ok = self.client.post(
            "/api/recommendations/fertilizer/",
            {"crop_name": "Rice", "nitrogen": 40, "phosphorus": 30, "potassium": 35, "ph": 6.5},
            format="json",
        )
        self.assertEqual(fert_ok.status_code, status.HTTP_201_CREATED)
        self.assertTrue(fert_ok.data["complete"])

        # 5. IoT Safety Interlock
        dev_res = self.client.post(
            "/api/irrigation/",
            {
                "farm": farm_id,
                "device_code": "ESP32-TEST-99",
                "name": "Test Drip Node",
                "hardware_type": "ESP32",
            },
            format="json",
        )
        self.assertEqual(dev_res.status_code, status.HTTP_201_CREATED)
        dev_id = dev_res.data["id"]

        blocked_res = self.client.post(
            f"/api/irrigation/{dev_id}/control/",
            {"action": "ON", "explicit_user_authorization": False},
            format="json",
        )
        self.assertEqual(blocked_res.status_code, status.HTTP_400_BAD_REQUEST)

        auth_res = self.client.post(
            f"/api/irrigation/{dev_id}/control/",
            {"action": "ON", "explicit_user_authorization": True},
            format="json",
        )
        self.assertEqual(auth_res.status_code, status.HTTP_200_OK)
        self.assertTrue(auth_res.data["device"]["irrigation_active"])

        # 6. Finance Summary
        self.client.post(
            "/api/finance/",
            {
                "transaction_type": "expense",
                "category": "seeds",
                "title": "Seeds",
                "amount": 5000,
                "transaction_date": str(today),
            },
            format="json",
        )
        self.client.post(
            "/api/finance/",
            {
                "transaction_type": "income",
                "category": "crop_sale",
                "title": "Harvest",
                "amount": 18000,
                "transaction_date": str(today),
            },
            format="json",
        )
        fin_sum = self.client.get("/api/finance/summary/")
        self.assertEqual(fin_sum.status_code, status.HTTP_200_OK)
        self.assertEqual(fin_sum.data["net_profit_loss"], 13000.0)

        # 7. Disease Detection OpenCV Pipeline
        buf = io.BytesIO()
        Image.new("RGB", (128, 128), color=(34, 139, 34)).save(buf, format="PNG")
        buf.seek(0)
        img_file = SimpleUploadedFile("leaf.png", buf.read(), content_type="image/png")
        dis_res = self.client.post(
            "/api/disease-detection/predict/",
            {"image": img_file, "crop_label": "Rice"},
            format="multipart",
        )
        self.assertEqual(dis_res.status_code, status.HTTP_201_CREATED)
        self.assertIn("opencv_preprocessing", dis_res.data["analysis"])

        # 8. Market Prices Reference Data
        mkt_res = self.client.get("/api/market-prices/")
        self.assertEqual(mkt_res.status_code, status.HTTP_200_OK)
        self.assertGreater(len(mkt_res.data["results"]), 0)

        # 9. Admin RBAC Check
        farmer_admin_try = self.client.get("/api/analytics/admin-dashboard/")
        self.assertEqual(farmer_admin_try.status_code, status.HTTP_403_FORBIDDEN)

        self._auth_admin()
        admin_res = self.client.get("/api/analytics/admin-dashboard/")
        self.assertEqual(admin_res.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(admin_res.data["system_totals"]["total_farms"], 1)
