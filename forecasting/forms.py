from django import forms
from .predictor import (
    DESIGN_TYPES, FABRICS, COLORS, PATTERNS, LOCATIONS, FESTIVALS, SEASONS, get_catalog_items
)


class SKUForecastForm(forms.Form):
    sku = forms.ChoiceField(
        choices=[],
        label="Select Garment SKU",
        widget=forms.Select(attrs={'class': 'form-select form-select-lg shadow-sm', 'id': 'skuSelect'})
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['sku'].choices = [
            (item['sku'], f"{item['sku']} - {item['name']} (INR {item['price']})") for item in get_catalog_items()
        ]
    last_month_qun = forms.FloatField(
        label="Last Month Sales (Units)",
        min_value=0,
        required=False,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'id': 'lastMonthQunInput',
            'placeholder': 'Auto-estimated from attributes if blank or 0'
        })
    )
    location = forms.ChoiceField(
        choices=[(k, k) for k in LOCATIONS.keys()],
        initial="Surat",
        label="Target Market / Location",
        widget=forms.Select(attrs={'class': 'form-select', 'id': 'locationSelect'})
    )
    festival_name = forms.ChoiceField(
        choices=[(k, k) for k in FESTIVALS.keys()],
        initial="Wedding Season",
        label="Upcoming Festival / Event",
        widget=forms.Select(attrs={'class': 'form-select', 'id': 'festivalSelect'})
    )
    season = forms.ChoiceField(
        choices=[(k, k) for k in SEASONS.keys()],
        initial="Winter",
        label="Target Season",
        widget=forms.Select(attrs={'class': 'form-select', 'id': 'seasonSelect'})
    )
    avg_temp_c = forms.FloatField(
        label="Expected Avg Temperature (°C)",
        initial=24.0,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'step': '0.5'})
    )
    rainfall_mm = forms.FloatField(
        label="Expected Monthly Rainfall (mm)",
        initial=10.0,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'step': '1.0'})
    )


class CustomForecastForm(forms.Form):
    product_name = forms.CharField(
        max_length=200,
        initial="Custom Festive Garment",
        label="Garment / Style Title",
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Designer Festive Anarkali'})
    )
    design_type = forms.ChoiceField(
        choices=[(k, k) for k in DESIGN_TYPES.keys()],
        initial="Saree",
        label="Design Type / Category",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    fabric = forms.ChoiceField(
        choices=[(k, k) for k in FABRICS.keys()],
        initial="Silk",
        label="Fabric Material",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    color = forms.ChoiceField(
        choices=[(k, k) for k in COLORS.keys()],
        initial="Red",
        label="Primary Color",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    pattern = forms.ChoiceField(
        choices=[(k, k) for k in PATTERNS.keys()],
        initial="Zari",
        label="Design Pattern / Work",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    price_inr = forms.FloatField(
        initial=3999,
        label="Retail Price (INR)",
        widget=forms.NumberInput(attrs={'class': 'form-control'})
    )
    # for customer we can give the last month quntity
    # last_month_qun = forms.FloatField(
    #     initial=450,
    #     label="Last Month Sales Quantity (Units)",
    #     widget=forms.NumberInput(attrs={'class': 'form-control'})
    # )
    location = forms.ChoiceField(
        choices=[(k, k) for k in LOCATIONS.keys()],
        initial="Mumbai",
        label="Target Market Location",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    festival_name = forms.ChoiceField(
        choices=[(k, k) for k in FESTIVALS.keys()],
        initial="Navratri / Diwali",
        label="Upcoming Festival",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    season = forms.ChoiceField(
        choices=[(k, k) for k in SEASONS.keys()],
        initial="Winter",
        label="Season",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    avg_temp_c = forms.FloatField(
        initial=26.0,
        label="Expected Avg Temperature (°C)",
        widget=forms.NumberInput(attrs={'class': 'form-control', 'step': '0.5'})
    )
    rainfall_mm = forms.FloatField(
        initial=5.0,
        label="Expected Rainfall (mm)",
        widget=forms.NumberInput(attrs={'class': 'form-control', 'step': '1.0'})
    )


class BatchCatalogConditionForm(forms.Form):
    location = forms.ChoiceField(
        choices=[(k, k) for k in LOCATIONS.keys()],
        initial="Surat",
        label="Target Market Location",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    festival_name = forms.ChoiceField(
        choices=[(k, k) for k in FESTIVALS.keys()],
        initial="Wedding Season",
        label="Upcoming Festival",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    season = forms.ChoiceField(
        choices=[(k, k) for k in SEASONS.keys()],
        initial="Winter",
        label="Season",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    avg_temp_c = forms.FloatField(
        initial=23.5,
        label="Avg Temperature (°C)",
        widget=forms.NumberInput(attrs={'class': 'form-control', 'step': '0.5'})
    )
    rainfall_mm = forms.FloatField(
        initial=0.0,
        label="Rainfall (mm)",
        widget=forms.NumberInput(attrs={'class': 'form-control', 'step': '1.0'})
    )
class AddDesignForm(forms.Form):
    sku = forms.CharField(
        max_length=50,
        required=False,
        label="Design SKU Code",
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. SKU021 (leave blank to auto-generate)'})
    )
    name = forms.CharField(
        max_length=200,
        required=True,
        label="Design Name / Title",
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Emerald Green Embroidered Silk Saree'})
    )
    design_type = forms.ChoiceField(
        choices=[(k, k) for k in DESIGN_TYPES.keys()],
        initial="Saree",
        label="Category / Design Type",
        widget=forms.Select(attrs={'class': 'form-select', 'id': 'designTypeSelect'})
    )
    fabric = forms.ChoiceField(
        choices=[(k, k) for k in FABRICS.keys()],
        initial="Silk",
        label="Fabric Material",
        widget=forms.Select(attrs={'class': 'form-select', 'id': 'fabricSelect'})
    )
    color = forms.ChoiceField(
        choices=[(k, k) for k in COLORS.keys()],
        initial="Red",
        label="Color Hue",
        widget=forms.Select(attrs={'class': 'form-select', 'id': 'colorSelect'})
    )
    pattern = forms.ChoiceField(
        choices=[(k, k) for k in PATTERNS.keys()],
        initial="Zari",
        label="Pattern / Work Style",
        widget=forms.Select(attrs={'class': 'form-select', 'id': 'patternSelect'})
    )
    price_inr = forms.IntegerField(
        min_value=100,
        initial=3499,
        required=True,
        label="Unit Price (INR)",
        widget=forms.NumberInput(attrs={'class': 'form-control', 'id': 'priceInput'})
    )
    # in that new design have not last month sale
    # last_month_sales = forms.IntegerField(
    #     min_value=0,
    #     initial=1500,
    #     required=True,
    #     label="Baseline Monthly Sales Quantity (Units)",
    #     widget=forms.NumberInput(attrs={'class': 'form-control', 'id': 'salesInput'})
    # )
    image = forms.FileField(
        required=False,
        label="Garment Photo / Artwork",
        widget=forms.FileInput(attrs={'class': 'form-control', 'id': 'imageInput', 'accept': 'image/*'})
    )
    description = forms.CharField(
        required=False,
        label="Design Description & Notes",
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Notes about the collection, artisan details, or styling.'})
    )

