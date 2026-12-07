from django.urls import path
from . import views

app_name = "forecasting"

urlpatterns = [
    path("", views.dashboard_view, name="dashboard"),
    path("forecast/sku/", views.sku_forecast_view, name="sku_forecast"),
    path("forecast/custom/", views.custom_forecast_view, name="custom_forecast"),
    path("forecast/catalog/", views.catalog_forecast_view, name="catalog_forecast"),
    path("forecast/catalog/export/", views.export_catalog_csv, name="export_catalog_csv"),
    path("analytics/", views.analytics_view, name="analytics"),
    path("model-info/", views.model_info_view, name="model_info"),
    path("return-risk/", views.return_risk_view, name="return_risk"),
    
    # User Design Management & Excel Integration
    path("design/add/", views.add_design_view, name="add_design"),
    path("design/excel/download/", views.download_design_excel, name="download_design_excel"),
    
    # REST API Endpoints
    path("api/predict/", views.api_predict, name="api_predict"),
    path("api/return-risk/", views.api_return_risk, name="api_return_risk"),
    path("api/catalog/", views.api_catalog, name="api_catalog"),
    path("api/sku/<str:sku_code>/", views.api_sku_details, name="api_sku_details"),
    path("api/realtime-db/", views.api_realtime_db, name="api_realtime_db"),
]
