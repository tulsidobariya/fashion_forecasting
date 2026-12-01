from django.db import models
class SKUItem(models.Model):
    sku = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=200)
    design_type = models.CharField(max_length=100)
    fabric = models.CharField(max_length=100)
    color = models.CharField(max_length=100)
    pattern = models.CharField(max_length=100)
    price_inr = models.IntegerField()
    image_filename = models.CharField(max_length=255, blank=True)
    image_file = models.FileField(upload_to="designs/", blank=True, null=True)
    image_index = models.IntegerField(default=0)
    last_month_sales = models.IntegerField(default=0)
    avg_monthly_sales = models.FloatField(default=0.0)
    is_new_design = models.BooleanField(default=False)
    latest_forecast_units = models.IntegerField(default=0)
    latest_estimated_revenue = models.FloatField(default=0.0)
    latest_growth_pct = models.FloatField(default=0.0)
    latest_demand_level = models.CharField(max_length=50, blank=True, default="")
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True, null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True, null=True, blank=True)

    class Meta:
        ordering = ['sku']

    def __str__(self):
        return f"{self.sku} - {self.name} (INR {self.price_inr})"


class PredictionRecord(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    sku_item = models.ForeignKey(SKUItem, on_delete=models.SET_NULL, null=True, blank=True)
    sku_code = models.CharField(max_length=50, blank=True)
    product_name = models.CharField(max_length=200, blank=True)
    
    # Garment Features
    design_type = models.CharField(max_length=50)
    fabric = models.CharField(max_length=50)
    color = models.CharField(max_length=50)
    pattern = models.CharField(max_length=50)
    price_inr = models.FloatField()
    last_month_qun = models.FloatField()
    baseline_estimated = models.BooleanField(default=False)
    
    # External Factors
    location = models.CharField(max_length=100)
    festival_name = models.CharField(max_length=100)
    festival_strength = models.IntegerField(default=0)
    festival_flag = models.IntegerField(default=0)
    season = models.CharField(max_length=50)
    avg_temp_c = models.FloatField()
    rainfall_mm = models.FloatField()
    
    # Model Outputs
    forecasted_units = models.IntegerField()
    raw_prediction = models.FloatField()
    estimated_revenue = models.FloatField()
    growth_pct = models.FloatField(default=0.0)
    demand_level = models.CharField(max_length=50)
    recommendation = models.TextField(blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Forecast #{self.id}: {self.sku_code or self.design_type} -> {self.forecasted_units} units"
