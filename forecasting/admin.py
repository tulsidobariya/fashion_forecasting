from django.contrib import admin
from .models import SKUItem, PredictionRecord


@admin.register(SKUItem)
class SKUItemAdmin(admin.ModelAdmin):
    list_display = (
        "sku", "name", "design_type", "fabric", "color", "pattern",
        "price_inr", "last_month_sales", "is_new_design",
        "latest_forecast_units", "latest_estimated_revenue", "latest_growth_pct", "latest_demand_level"
    )
    list_filter = ("design_type", "fabric", "color", "is_new_design", "latest_demand_level")
    search_fields = ("sku", "name", "pattern")


@admin.register(PredictionRecord)
class PredictionRecordAdmin(admin.ModelAdmin):
    list_display = (
        "created_at", "sku_code", "product_name", "location", "season",
        "last_month_qun", "baseline_estimated", "forecasted_units",
        "estimated_revenue", "growth_pct", "demand_level"
    )
    list_filter = ("demand_level", "baseline_estimated", "location", "season", "festival_name")
    search_fields = ("sku_code", "product_name")
    readonly_fields = ("created_at", "raw_prediction")
