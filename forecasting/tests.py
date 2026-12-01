import json
from django.test import TestCase, Client
from django.urls import reverse
from forecasting.models import SKUItem, PredictionRecord
from forecasting.predictor import SKU_CATALOG


class FashionForecastingTests(TestCase):
    def setUp(self):
        self.client = Client()
        # Create a sample SKUItem
        self.sku = SKUItem.objects.create(
            sku="SKU001",
            name="Royal Banarasi Silk Saree",
            design_type="Saree",
            fabric="Silk",
            color="Red",
            pattern="Zari",

            
            price_inr=1499,
            image_filename="1767861041_e1.jpeg",
            image_index=0,
            last_month_sales=540,
            avg_monthly_sales=61.0
        )


    def test_dashboard_view(self):
        response = self.client.get(reverse("forecasting:dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "FashionSales AI")

    def test_sku_forecast_get(self):
        response = self.client.get(reverse("forecasting:sku_forecast"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "SKU Demand Forecaster")

    def test_sku_forecast_post(self):
        post_data = {
            "sku": "SKU001",
            "last_month_qun": 540,
            "location": "Surat",
            "festival_name": "Wedding Season",
            "season": "Winter",
            "avg_temp_c": 22.0,
            "rainfall_mm": 0.0,
        }
        response = self.client.post(reverse("forecasting:sku_forecast"), data=post_data)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Forecast Complete")
        self.assertTrue(PredictionRecord.objects.filter(sku_code="SKU001").exists())

    def test_custom_forecast_post(self):
        post_data = {
            "product_name": "Festive Velvet Anarkali",
            "design_type": "Kurta",
            "fabric": "Silk Blend",
            "color": "Maroon",
            "pattern": "Embroidered",
            "price_inr": 2999,
            "last_month_qun": 400,
            "location": "Delhi",
            "festival_name": "Navratri / Diwali",
            "season": "Winter",
            "avg_temp_c": 20.0,
            "rainfall_mm": 0.0,
        }
        response = self.client.post(reverse("forecasting:custom_forecast"), data=post_data)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Forecast Generated")

    def test_catalog_forecast_view(self):
        response = self.client.get(reverse("forecasting:catalog_forecast"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Batch Catalog Forecasting")

    def test_analytics_view(self):
        response = self.client.get(reverse("forecasting:analytics"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Fashion Demand Analytics")

    def test_model_info_view(self):
        response = self.client.get(reverse("forecasting:model_info"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "fashionsales.h5")

    def test_api_predict_endpoint(self):
        payload = {
            "sku": "SKU001",
            "last_month_qun": 500,
            "location": "Mumbai",
            "festival_name": "Wedding Season",
            "season": "Winter",
            "avg_temp_c": 25.0,
            "rainfall_mm": 0.0,
        }
        response = self.client.post(
            reverse("forecasting:api_predict"),
            data=json.dumps(payload),
            content_type="application/json"
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["status"], "success")
        self.assertIn("forecasted_units", data["prediction"])
        self.assertIn("estimated_revenue_inr", data["prediction"])

    def test_api_sku_details_endpoint(self):
        response = self.client.get(reverse("forecasting:api_sku_details", args=["SKU001"]))
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["status"], "success")
        self.assertEqual(data["sku"]["sku"], "SKU001")

    def test_add_design_get(self):
        response = self.client.get(reverse("forecasting:add_design"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Add User Design")

    def test_add_design_post_and_excel_sync(self):
        post_data = {
            "sku": "SKU999",
            "name": "Test Emerald Embroidered Saree",
            "design_type": "Saree",
            "fabric": "Silk",
            "color": "Pastel Green",
            "pattern": "Embroidered",
            "price_inr": 4500,
            "last_month_sales": 320,
            "description": "Artisan green silk festive saree with rich embroidery.",
        }
        response = self.client.post(reverse("forecasting:add_design"), data=post_data)
        # Should redirect to SKU forecast
        self.assertEqual(response.status_code, 302)
        self.assertIn("SKU999", response.url)
        # Verify in DB
        self.assertTrue(SKUItem.objects.filter(sku="SKU999").exists())

    def test_download_design_excel(self):
        response = self.client.get(reverse("forecasting:download_design_excel"))
        self.assertEqual(response.status_code, 200)
        self.assertIn("spreadsheet", response.headers.get("Content-Type", "") or "excel")
