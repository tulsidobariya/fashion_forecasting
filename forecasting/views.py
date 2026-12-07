import json
import csv
from pathlib import Path
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse, HttpResponse, FileResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib import messages
from django.conf import settings
from django.core.files.storage import default_storage

from django.db.models import Avg
from .models import SKUItem, PredictionRecord
from .forms import SKUForecastForm, CustomForecastForm, BatchCatalogConditionForm, AddDesignForm
from .predictor import (
    predict_sales, predict_catalog_for_condition,
    SKU_CATALOG, SKU_MAP, DESIGN_TYPES, FABRICS, COLORS, PATTERNS, LOCATIONS, FESTIVALS, SEASONS, get_model,
    get_next_available_sku, register_new_sku_in_catalog, get_catalog_items, get_catalog_map, get_sku_item
)
from .excel_service import (
    append_design_to_excel, LOCAL_CATALOG_XLSX, DESIGN_XLSX, DATASET_2400_XLSX, initialize_local_excel_if_needed
)


def dashboard_view(request):
    """Main dashboard with KPI cards, quick forecast, and recent history."""
    catalog_items = get_catalog_items()
    total_predictions = PredictionRecord.objects.count()
    recent_records = PredictionRecord.objects.all()[:6]

    avg_forecast = 0
    if total_predictions > 0:
        avg_val = PredictionRecord.objects.aggregate(avg=Avg("forecasted_units")).get("avg") or 0
        avg_forecast = round(avg_val)

    # Fast test prediction for the hero section
    sample_hero = predict_sales(
        last_month_qun=540,
        design_type="Saree",
        fabric="Silk",
        color="Red",
        pattern="Zari",
        price_inr=1499,
        image_index=0,
        location="Surat",
        festival_name="Wedding Season",
        season="Winter",
        avg_temp_c=22.5,
        rainfall_mm=0.0
    )

    context = {
        "total_skus": len(catalog_items),
        "total_predictions": total_predictions,
        "avg_forecast": avg_forecast,
        "recent_records": recent_records,
        "featured_skus": catalog_items[:4],
        "sample_hero": sample_hero,
    }
    return render(request, "forecasting/dashboard.html", context)


def sku_forecast_view(request):
    """Forecast sales for an existing or newly added SKU in the SQL catalog."""
    prediction_result = None
    selected_sku_info = None
    catalog_map = get_catalog_map()
    catalog_items = get_catalog_items()

    if request.method == "POST":
        form = SKUForecastForm(request.POST)
        if form.is_valid():
            sku_code = form.cleaned_data["sku"]
            last_month_qun = form.cleaned_data.get("last_month_qun")
            location = form.cleaned_data["location"]
            festival_name = form.cleaned_data["festival_name"]
            season = form.cleaned_data["season"]
            avg_temp_c = form.cleaned_data["avg_temp_c"]
            rainfall_mm = form.cleaned_data["rainfall_mm"]

            sku_meta = get_sku_item(sku_code) or (catalog_items[0] if catalog_items else SKU_CATALOG[0])
            selected_sku_info = sku_meta

            if last_month_qun is None or last_month_qun <= 0:
                effective_input_qun = sku_meta.get("last_month_sales") or None
                if effective_input_qun is not None and effective_input_qun <= 0:
                    effective_input_qun = None
            else:
                effective_input_qun = last_month_qun

            res = predict_sales(
                last_month_qun=effective_input_qun,
                design_type=sku_meta["design_type"],
                fabric=sku_meta["fabric"],
                color=sku_meta["color"],
                pattern=sku_meta["pattern"],
                price_inr=sku_meta["price"],
                image_index=sku_meta.get("image_index", 0),
                location=location,
                festival_name=festival_name,
                season=season,
                avg_temp_c=avg_temp_c,
                rainfall_mm=rainfall_mm,
            )
            prediction_result = res

            # Save prediction record in SQL database and update SKU latest stats in real time
            db_sku = SKUItem.objects.filter(sku=sku_code).first()
            fest_meta = FESTIVALS.get(festival_name, {"strength": 0, "flag": 0})
            PredictionRecord.objects.create(
                sku_item=db_sku,
                sku_code=sku_code,
                product_name=sku_meta["name"],
                design_type=sku_meta["design_type"],
                fabric=sku_meta["fabric"],
                color=sku_meta["color"],
                pattern=sku_meta["pattern"],
                price_inr=sku_meta["price"],
                last_month_qun=res["last_month_qun"],
                baseline_estimated=res["baseline_estimated"],
                location=location,
                festival_name=festival_name,
                festival_strength=fest_meta.get("strength", 0),
                festival_flag=fest_meta.get("flag", 0),
                season=season,
                avg_temp_c=avg_temp_c,
                rainfall_mm=rainfall_mm,
                forecasted_units=res["forecasted_units"],
                raw_prediction=res["raw_prediction"],
                estimated_revenue=res["estimated_revenue_inr"],
                growth_pct=res["growth_pct"],
                demand_level=res["demand_level"],
                recommendation=res["recommendation"],
            )
            if db_sku:
                update_fields = [
                    "latest_forecast_units",
                    "latest_estimated_revenue",
                    "latest_growth_pct",
                    "latest_demand_level",
                    "updated_at",
                ]
                # Save the entered last-month sales for designs that have none yet
                if last_month_qun and last_month_qun > 0 and (db_sku.last_month_sales or 0) == 0:
                    db_sku.last_month_sales = int(last_month_qun)
                    db_sku.is_new_design = False
                    update_fields += ["last_month_sales", "is_new_design"]

                db_sku.latest_forecast_units = res["forecasted_units"]
                db_sku.latest_estimated_revenue = res["estimated_revenue_inr"]
                db_sku.latest_growth_pct = res["growth_pct"]
                db_sku.latest_demand_level = res["demand_level"]
                db_sku.save(update_fields=update_fields)

            messages.success(request, f"Sales forecast generated successfully for {sku_code}!")
    else:
        requested_sku = request.GET.get("sku")
        default_sku = catalog_map.get(requested_sku) if requested_sku in catalog_map else (catalog_items[0] if catalog_items else SKU_CATALOG[0])
        selected_sku_info = default_sku
        initial_sales = default_sku.get("last_month_sales") or None
        if initial_sales is not None and initial_sales <= 0:
            initial_sales = None
        form = SKUForecastForm(initial={
            "sku": default_sku["sku"],
            "last_month_qun": initial_sales,
            "location": "Surat",
            "festival_name": "Wedding Season",
            "season": "Winter",
            "avg_temp_c": 22.0,
            "rainfall_mm": 0.0,
        })

    # Catalog dictionary for fast live client-side autofill from SQL DB
    catalog_json = json.dumps(catalog_map)

    context = {
        "form": form,
        "prediction_result": prediction_result,
        "selected_sku_info": selected_sku_info,
        "catalog_json": catalog_json,
    }
    return render(request, "forecasting/sku_forecast.html", context)


def custom_forecast_view(request):
    """Forecast sales for new/custom garment attributes without needing last month sales."""
    prediction_result = None

    if request.method == "POST":
        form = CustomForecastForm(request.POST)
        if form.is_valid():
            p_name = form.cleaned_data["product_name"]
            d_type = form.cleaned_data["design_type"]
            fab = form.cleaned_data["fabric"]
            col = form.cleaned_data["color"]
            pat = form.cleaned_data["pattern"]
            price = form.cleaned_data["price_inr"]
            loc = form.cleaned_data["location"]
            fest = form.cleaned_data["festival_name"]
            season = form.cleaned_data["season"]
            temp = form.cleaned_data["avg_temp_c"]
            rain = form.cleaned_data["rainfall_mm"]

            res = predict_sales(
                last_month_qun=None,
                design_type=d_type,
                fabric=fab,
                color=col,
                pattern=pat,
                price_inr=price,
                image_index=0,
                location=loc,
                festival_name=fest,
                season=season,
                avg_temp_c=temp,
                rainfall_mm=rain,
            )
            prediction_result = res

            fest_meta = FESTIVALS.get(fest, {"strength": 0, "flag": 0})
            PredictionRecord.objects.create(
                sku_code="CUSTOM",
                product_name=p_name,
                design_type=d_type,
                fabric=fab,
                color=col,
                pattern=pat,
                price_inr=price,
                last_month_qun=res["last_month_qun"],
                baseline_estimated=True,
                location=loc,
                festival_name=fest,
                festival_strength=fest_meta.get("strength", 0),
                festival_flag=fest_meta.get("flag", 0),
                season=season,
                avg_temp_c=temp,
                rainfall_mm=rain,
                forecasted_units=res["forecasted_units"],
                raw_prediction=res["raw_prediction"],
                estimated_revenue=res["estimated_revenue_inr"],
                growth_pct=res["growth_pct"],
                demand_level=res["demand_level"],
                recommendation=res["recommendation"],
            )
            messages.success(request, f"Custom garment forecast generated for '{p_name}'!")
    else:
        form = CustomForecastForm()

    context = {
        "form": form,
        "prediction_result": prediction_result,
    }
    return render(request, "forecasting/custom_forecast.html", context)


def catalog_forecast_view(request):
    """Batch forecast across all SQL catalog SKUs simultaneously."""
    if request.method == "POST":
        form = BatchCatalogConditionForm(request.POST)
        if form.is_valid():
            loc = form.cleaned_data["location"]
            fest = form.cleaned_data["festival_name"]
            season = form.cleaned_data["season"]
            temp = form.cleaned_data["avg_temp_c"]
            rain = form.cleaned_data["rainfall_mm"]
        else:
            loc, fest, season, temp, rain = "Surat", "Wedding Season", "Winter", 22.0, 0.0
    else:
        form = BatchCatalogConditionForm()
        loc, fest, season, temp, rain = "Surat", "Wedding Season", "Winter", 22.0, 0.0

    batch_data = predict_catalog_for_condition(
        location=loc,
        festival_name=fest,
        season=season,
        avg_temp_c=temp,
        rainfall_mm=rain
    )

    all_items = batch_data["catalog_results"]
    total_count = len(all_items)
    saree_count = sum(1 for i in all_items if i["design_type"].lower() == "saree")
    kurta_count = sum(1 for i in all_items if i["design_type"].lower() == "kurta")
    baby_count = sum(1 for i in all_items if i["design_type"].lower() == "baby")

    # Optional filter by garment category
    category_filter = request.GET.get("category", "All")
    items = all_items
    if category_filter and category_filter != "All":
        items = [i for i in items if i["design_type"].lower() == category_filter.lower()]

    context = {
        "form": form,
        "items": items,
        "total_units": batch_data["total_units"],
        "total_revenue": batch_data["total_revenue"],
        "top_sku": batch_data["top_sku"],
        "condition": batch_data["condition"],
        "category_filter": category_filter,
        "total_count": total_count,
        "saree_count": saree_count,
        "kurta_count": kurta_count,
        "baby_count": baby_count,
    }
    return render(request, "forecasting/catalog_forecast.html", context)


def export_catalog_csv(request):
    """Export current batch forecast table to CSV."""
    loc = request.GET.get("location", "Surat")
    fest = request.GET.get("festival", "Wedding Season")
    season = request.GET.get("season", "Winter")

    batch_data = predict_catalog_for_condition(location=loc, festival_name=fest, season=season)

    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = f'attachment; filename="fashion_sales_forecast_{loc}_{season}.csv"'

    writer = csv.writer(response)
    writer.writerow([
        "SKU", "Name", "Design Type", "Fabric", "Color", "Pattern",
        "Price (INR)", "Last Month Sales", "Forecasted Units", "Estimated Revenue (INR)", "Growth %", "Demand Level"
    ])

    for item in batch_data["catalog_results"]:
        writer.writerow([
            item["sku"],
            item["name"],
            item["design_type"],
            item["fabric"],
            item["color"],
            item["pattern"],
            item["price"],
            item["last_month_qun"],
            item["forecasted_units"],
            item["estimated_revenue_inr"],
            item["growth_pct"],
            item["demand_level"],
        ])

    return response


def analytics_view(request):
    """Interactive analytics charts: category comparison, fabric popularity, regional demand."""
    batch_data = predict_catalog_for_condition(location="Surat", festival_name="Wedding Season", season="Winter")
    items = batch_data["catalog_results"]

    # Aggregations by Design Type
    category_data = {}
    for item in items:
        cat = item["design_type"]
        category_data[cat] = category_data.get(cat, 0) + item["forecasted_units"]

    # Aggregations by Fabric
    fabric_data = {}
    for item in items:
        fab = item["fabric"]
        fabric_data[fab] = fabric_data.get(fab, 0) + item["forecasted_units"]

    # Regional demand comparison across all 5 locations for top 3 SKUs
    locations = list(LOCATIONS.keys())
    regional_forecasts = {}
    for loc in locations:
        cond_res = predict_catalog_for_condition(location=loc, festival_name="Wedding Season", season="Winter")
        regional_forecasts[loc] = cond_res["total_units"]

    context = {
        "category_labels_json": json.dumps(list(category_data.keys())),
        "category_values_json": json.dumps(list(category_data.values())),
        "fabric_labels_json": json.dumps(list(fabric_data.keys())),
        "fabric_values_json": json.dumps(list(fabric_data.values())),
        "regional_labels_json": json.dumps(list(regional_forecasts.keys())),
        "regional_values_json": json.dumps(list(regional_forecasts.values())),
        "total_units": batch_data["total_units"],
        "total_revenue": batch_data["total_revenue"],
    }
    return render(request, "forecasting/analytics.html", context)


def model_info_view(request):
    """Display deep learning neural network architecture, layers, and feature mappings."""
    model = get_model()
    
    layers_info = []
    for layer in model.layers:
        layers_info.append({
            "name": layer.name,
            "type": layer.__class__.__name__,
            "units": getattr(layer, "units", "N/A"),
            "activation": getattr(getattr(layer, "activation", None), "__name__", "linear"),
            "trainable": layer.trainable,
            "params": layer.count_params(),
        })

    features_list = [
        {"idx": 0, "name": "last_month_qun", "type": "Numeric (float)", "desc": "Previous month total units sold for this SKU"},
        {"idx": 1, "name": "Design_Type", "type": "Categorical (int)", "desc": "Garment type: Kurta (0), Saree (1), baby (2)"},
        {"idx": 2, "name": "Fabric", "type": "Categorical (int)", "desc": "11 fabric categories (Silk, Cotton, Georgette, etc.)"},
        {"idx": 3, "name": "Color", "type": "Categorical (int)", "desc": "15 color hues (Red, Green, Blue, Maroon, etc.)"},
        {"idx": 4, "name": "Pattern", "type": "Categorical (int)", "desc": "12 patterns (Zari, Floral, Brocade, Bandhani, etc.)"},
        {"idx": 5, "name": "Price_INR", "type": "Numeric (float)", "desc": "Garment unit retail price in INR"},
        {"idx": 6, "name": "Image_File", "type": "Categorical (int)", "desc": "Garment visual asset index (0-19)"},
        {"idx": 7, "name": "final_image", "type": "Categorical (int)", "desc": "Garment catalog image mapping code (0-19)"},
        {"idx": 8, "name": "next_month_Location", "type": "Categorical (int)", "desc": "Target city: Ahmedabad, Delhi, Jaipur, Mumbai, Surat"},
        {"idx": 9, "name": "next_month_Festival_Flag", "type": "Binary (0/1)", "desc": "Whether upcoming month contains a key cultural festival"},
        {"idx": 10, "name": "next_month_Festival_Name", "type": "Categorical (int)", "desc": "Festival label (Diwali, Wedding, Eid, Holi, etc.)"},
        {"idx": 11, "name": "next_month_Festival_Strength", "type": "Ordinal (0-3)", "desc": "Commercial impact strength score of festival"},
        {"idx": 12, "name": "next_month_Season", "type": "Categorical (int)", "desc": "Monsoon (0), Post-Monsoon (1), Summer (2), Winter (3)"},
        {"idx": 13, "name": "next_month_Avg_Temp_C", "type": "Numeric (float)", "desc": "Expected average regional temperature in °C"},
        {"idx": 14, "name": "next_month_Rainfall_mm", "type": "Numeric (float)", "desc": "Expected regional precipitation in millimeters"},
    ]

    context = {
        "model_name": "fashionsales.h5 (Keras Sequential)",
        "layers": layers_info,
        "features": features_list,
        "total_params": model.count_params(),
        "loss_fn": "Mean Squared Error (MSE)",
        "evaluation_metrics": ["MAE", "R2 Score: ~0.931 (RandomForest benchmark: 0.93)"],
    }
    return render(request, "forecasting/model_info.html", context)


# ---------------- REST API ENDPOINTS ----------------

@csrf_exempt
def api_predict(request):
    """JSON REST API for sales predictions."""
    if request.method != "POST":
        return JsonResponse({"error": "POST request required"}, status=405)

    try:
        data = json.loads(request.body.decode("utf-8")) if request.body else request.POST

        sku = data.get("sku")
        item = get_sku_item(sku) if sku else None
        if item:
            design_type = item["design_type"]
            fabric = item["fabric"]
            color = item["color"]
            pattern = item["pattern"]
            price_inr = float(item["price"])
            image_index = item.get("image_index", 0)
            raw_lmq = data.get("last_month_qun", item.get("last_month_sales", 0))
            last_month_qun = float(raw_lmq) if raw_lmq not in (None, "") else None
            if last_month_qun is not None and last_month_qun <= 0:
                last_month_qun = None
        else:
            design_type = data.get("design_type", "Saree")
            fabric = data.get("fabric", "Silk")
            color = data.get("color", "Red")
            pattern = data.get("pattern", "Zari")
            price_inr = float(data.get("price_inr", 4999))
            image_index = int(data.get("image_index", 0))
            raw_lmq = data.get("last_month_qun")
            last_month_qun = float(raw_lmq) if raw_lmq not in (None, "", 0, "0") else None

        location = data.get("location", "Surat")
        festival_name = data.get("festival_name", "Wedding Season")
        season = data.get("season", "Winter")
        avg_temp_c = float(data.get("avg_temp_c", 22.0))
        rainfall_mm = float(data.get("rainfall_mm", 0.0))

        res = predict_sales(
            last_month_qun=last_month_qun,
            design_type=design_type,
            fabric=fabric,
            color=color,
            pattern=pattern,
            price_inr=price_inr,
            image_index=image_index,
            location=location,
            festival_name=festival_name,
            season=season,
            avg_temp_c=avg_temp_c,
            rainfall_mm=rainfall_mm,
        )

        return JsonResponse({
            "status": "success",
            "model": "fashionsales.h5",
            "prediction": res,
        })
    except Exception as e:
        return JsonResponse({"status": "error", "message": str(e)}, status=400)


def api_catalog(request):
    """JSON REST API returning all SQL SKUs and default batch forecasts."""
    loc = request.GET.get("location", "Surat")
    fest = request.GET.get("festival", "Wedding Season")
    season = request.GET.get("season", "Winter")
    temp = float(request.GET.get("temp", 22.0))
    rain = float(request.GET.get("rain", 0.0))

    try:
        data = predict_catalog_for_condition(
            location=loc,
            festival_name=fest,
            season=season,
            avg_temp_c=temp,
            rainfall_mm=rain
        )
        return JsonResponse({"status": "success", "data": data})
    except Exception as e:
        return JsonResponse({"status": "error", "message": str(e)}, status=400)


def api_sku_details(request, sku_code):
    """Return JSON details for a specific SKU from SQL database."""
    item = get_sku_item(sku_code)
    if item:
        return JsonResponse({"status": "success", "sku": item})
    return JsonResponse({"status": "error", "message": f"SKU '{sku_code}' not found"}, status=404)


@csrf_exempt
def api_realtime_db(request):
    """Real-time SQL endpoint: GET latest catalog & predictions, POST live sales updates."""
    if request.method == "POST":
        try:
            data = json.loads(request.body.decode("utf-8")) if request.body else request.POST
            sku_code = data.get("sku")
            sku_obj = get_object_or_404(SKUItem, sku=sku_code)
            if "last_month_sales" in data and data["last_month_sales"] not in (None, ""):
                sku_obj.last_month_sales = max(0, int(float(data["last_month_sales"])))
                sku_obj.is_new_design = sku_obj.last_month_sales == 0
            if "price_inr" in data and data["price_inr"] not in (None, ""):
                sku_obj.price_inr = int(float(data["price_inr"]))

            res = predict_sales(
                last_month_qun=sku_obj.last_month_sales if sku_obj.last_month_sales > 0 else None,
                design_type=sku_obj.design_type,
                fabric=sku_obj.fabric,
                color=sku_obj.color,
                pattern=sku_obj.pattern,
                price_inr=sku_obj.price_inr,
                image_index=sku_obj.image_index,
                location=data.get("location", "Surat"),
                festival_name=data.get("festival_name", "Wedding Season"),
                season=data.get("season", "Winter"),
            )
            sku_obj.latest_forecast_units = res["forecasted_units"]
            sku_obj.latest_estimated_revenue = res["estimated_revenue_inr"]
            sku_obj.latest_growth_pct = res["growth_pct"]
            sku_obj.latest_demand_level = res["demand_level"]
            sku_obj.save()
            return JsonResponse({"status": "success", "sku": sku_obj.sku, "prediction": res})
        except Exception as e:
            return JsonResponse({"status": "error", "message": str(e)}, status=400)

    items = get_catalog_items()
    recent = list(
        PredictionRecord.objects.values(
            "id", "created_at", "sku_code", "product_name",
            "last_month_qun", "baseline_estimated", "forecasted_units",
            "estimated_revenue", "growth_pct", "demand_level"
        )[:10]
    )
    return JsonResponse({
        "status": "success",
        "total_skus": len(items),
        "total_predictions": PredictionRecord.objects.count(),
        "skus": items,
        "recent_predictions": recent,
    })


# ---------------- USER DESIGN MANAGEMENT & EXCEL EXPORT ----------------

def add_design_view(request):
    """Allow user to add a new garment design (without last month sales), save in SQL & Excel, and forecast immediately."""
    initialize_local_excel_if_needed(SKU_CATALOG)
    catalog_items = get_catalog_items()

    if request.method == "POST":
        form = AddDesignForm(request.POST, request.FILES)
        if form.is_valid():
            sku = form.cleaned_data["sku"].strip() if form.cleaned_data.get("sku") else ""
            if not sku:
                sku = get_next_available_sku()

            name = form.cleaned_data["name"].strip()
            design_type = form.cleaned_data["design_type"]
            fabric = form.cleaned_data["fabric"]
            color = form.cleaned_data["color"]
            pattern = form.cleaned_data["pattern"]
            price_inr = int(form.cleaned_data["price_inr"])
            description = form.cleaned_data.get("description", "").strip()

            # Handle garment photo upload
            image_file = request.FILES.get("image")
            image_filename = ""
            if image_file:
                safe_name = f"{sku}_{image_file.name.replace(' ', '_')}"
                try:
                    static_img_dir = settings.BASE_DIR / "forecasting" / "static" / "images"
                    static_img_dir.mkdir(parents=True, exist_ok=True)
                    static_path = static_img_dir / safe_name
                    with open(static_path, "wb+") as dest:
                        for chunk in image_file.chunks():
                            dest.write(chunk)
                    image_filename = safe_name
                except Exception:
                    image_filename = f"{sku}.jpeg"
            else:
                if design_type == "Saree":
                    image_filename = "1767861041_e1.jpeg"
                elif design_type == "Kurta":
                    image_filename = "Kurta.jpeg"
                else:
                    image_filename = "k.jpeg"

            img_idx = len(catalog_items) % 20

            # Compute initial next-month forecast & estimated revenue based on design_type, color, fabric, pattern
            initial_forecast = predict_sales(
                last_month_qun=None,
                design_type=design_type,
                fabric=fabric,
                color=color,
                pattern=pattern,
                price_inr=price_inr,
                image_index=img_idx,
            )

            # 1. Save or update in SQLite SQL Database in real time
            sku_obj, created = SKUItem.objects.update_or_create(
                sku=sku,
                defaults={
                    "name": name,
                    "design_type": design_type,
                    "fabric": fabric,
                    "color": color,
                    "pattern": pattern,
                    "price_inr": price_inr,
                    "image_filename": image_filename,
                    "image_index": img_idx,
                    "last_month_sales": 0,
                    "avg_monthly_sales": float(initial_forecast["last_month_qun"]),
                    "is_new_design": True,
                    "latest_forecast_units": initial_forecast["forecasted_units"],
                    "latest_estimated_revenue": initial_forecast["estimated_revenue_inr"],
                    "latest_growth_pct": initial_forecast["growth_pct"],
                    "latest_demand_level": initial_forecast["demand_level"],
                    "description": description,
                }
            )

            fest_meta = FESTIVALS.get("Wedding Season", {"strength": 3, "flag": 1})
            PredictionRecord.objects.create(
                sku_item=sku_obj,
                sku_code=sku,
                product_name=name,
                design_type=design_type,
                fabric=fabric,
                color=color,
                pattern=pattern,
                price_inr=price_inr,
                last_month_qun=initial_forecast["last_month_qun"],
                baseline_estimated=True,
                location="Surat",
                festival_name="Wedding Season",
                festival_strength=fest_meta.get("strength", 3),
                festival_flag=fest_meta.get("flag", 1),
                season="Winter",
                avg_temp_c=24.0,
                rainfall_mm=10.0,
                forecasted_units=initial_forecast["forecasted_units"],
                raw_prediction=initial_forecast["raw_prediction"],
                estimated_revenue=initial_forecast["estimated_revenue_inr"],
                growth_pct=initial_forecast["growth_pct"],
                demand_level=initial_forecast["demand_level"],
                recommendation=initial_forecast["recommendation"],
            )

            # 2. Append design directly into Excel file(s)
            excel_results = append_design_to_excel(
                sku=sku,
                name=name,
                design_type=design_type,
                fabric=fabric,
                color=color,
                pattern=pattern,
                price_inr=price_inr,
                image_filename=image_filename,
                last_month_sales=0,
            )

            # 3. Register in runtime forecasting SKU_CATALOG & SKU_MAP
            new_item_dict = {
                "sku": sku,
                "name": name,
                "design_type": design_type,
                "fabric": fabric,
                "color": color,
                "pattern": pattern,
                "price": price_inr,
                "image_file": f"images/{sku}.jpg",
                "final_image": image_filename,
                "image_index": img_idx,
                "last_month_sales": 0,
                "avg_monthly_sales": float(initial_forecast["last_month_qun"]),
                "is_new_design": True,
                "description": description,
            }
            register_new_sku_in_catalog(new_item_dict)

            updated_files_str = ", ".join([Path(p).name for p in excel_results.get("files_updated", [])]) or "SQL catalog"
            messages.success(
                request,
                f"Design '{sku} - {name}' saved to SQL & ({updated_files_str})! "
                f"Projected: {initial_forecast['forecasted_units']} units | "
                f"Est. Revenue: INR {initial_forecast['estimated_revenue_inr']:,} | "
                f"Growth: {initial_forecast['growth_pct']}% ({initial_forecast['demand_level']})"
            )
            return redirect(f"/forecast/sku/?sku={sku}")
    else:
        form = AddDesignForm(initial={
            "sku": get_next_available_sku(),
            "price_inr": 3499,
        })

    all_designs = SKUItem.objects.all().order_by("id")


    context = {
        "form": form,
        "all_designs": all_designs,
        "total_designs": SKUItem.objects.count(),
        "next_sku": get_next_available_sku(),
        "design_xlsx_exists": DESIGN_XLSX.exists(),
        "dataset_xlsx_exists": DATASET_2400_XLSX.exists(),
    }
    return render(request, "forecasting/add_design.html", context)


def download_design_excel(request):
    """Download the updated Excel file directly in the browser."""
    initialize_local_excel_if_needed(SKU_CATALOG)

    target_file = DESIGN_XLSX if DESIGN_XLSX.exists() else LOCAL_CATALOG_XLSX
    if target_file.exists():
        return FileResponse(open(target_file, "rb"), as_attachment=True, filename=target_file.name)
    return HttpResponse("Excel file not found", status=404)


# ---------------- RETURN RISK MODEL ----------------

RETURN_STATES = [
    "Gujarat", "Maharashtra", "Uttar Pradesh", "Madhya Pradesh", "Bihar", "Rajasthan",
    "West Bengal", "Karnataka", "Telangana", "Tamil Nadu", "Delhi", "Haryana", "Punjab",
    "Odisha", "Jharkhand", "Chhattisgarh", "Andhra Pradesh", "Assam", "Kerala",
]


def _read_report_upload(upload):
    """Read an uploaded Flipkart sales report (.xlsx / .csv) into a DataFrame."""
    import pandas as pd
    name = upload.name.lower()
    if name.endswith(".csv"):
        return pd.read_csv(upload)
    if name.endswith(".xlsx"):
        return pd.read_excel(upload, sheet_name="Sales Report")
    if name.endswith(".xls"):
        raise ValueError("Old .xls files are not supported. Open it in Excel and Save As .xlsx, then upload again.")
    raise ValueError("Please upload a .xlsx or .csv Flipkart sales report.")


def return_risk_view(request):
    """Score a single order, or a whole Flipkart sales report, for return/cancellation risk."""
    from . import return_risk as rr

    context = {"states": RETURN_STATES, "single": None, "batch": None, "meta": None, "form": {}}
    try:
        context["meta"] = rr.load_bundle()["meta"]
        context["base_rate_pct"] = round(context["meta"]["base_return_rate"] * 100)
    except Exception as exc:
        context["model_error"] = str(exc)
        return render(request, "forecasting/return_risk.html", context)

    if request.method == "POST":
        mode = request.POST.get("mode", "single")
        try:
            if mode == "single":
                context["form"] = request.POST
                context["single"] = rr.predict_one({
                    "title": request.POST.get("title", ""),
                    "sku": request.POST.get("sku", ""),
                    "price_before": request.POST.get("price_before"),
                    "discount": request.POST.get("discount") or 0,
                    "order_type": request.POST.get("order_type", "Postpaid"),
                    "state": request.POST.get("state", ""),
                    "pincode": request.POST.get("pincode", ""),
                    "order_date": request.POST.get("order_date") or None,
                    "qty": request.POST.get("qty") or 1,
                })
            else:
                upload = request.FILES.get("report")
                if not upload:
                    raise ValueError("Choose a Flipkart sales report file first.")
                scored = rr.score_report(_read_report_upload(upload))
                if mode == "batch_csv":
                    resp = HttpResponse(content_type="text/csv")
                    resp["Content-Disposition"] = 'attachment; filename="return_risk_scored.csv"'
                    scored.to_csv(resp, index=False)
                    return resp
                counts = scored["risk_band"].value_counts().to_dict()
                context["batch"] = {
                    "total": len(scored),
                    "avg_risk_pct": round(float(scored["return_risk"].mean()) * 100, 1),
                    "counts": {k: counts.get(k, 0) for k in ("High", "Medium", "Low")},
                    "top": [
                        {"sku": str(r["SKU"]).replace('"', "").replace("SKU:", ""),
                         "order_type": r["Order Type"], "state": r["State"],
                         "risk_pct": round(float(r["return_risk"]) * 100, 1)}
                        for _, r in scored.head(25).iterrows()],
                }
        except Exception as exc:
            messages.error(request, f"Could not score: {exc}")

    return render(request, "forecasting/return_risk.html", context)


@csrf_exempt
def api_return_risk(request):
    """JSON API: POST {title, sku, price_before, discount, order_type, state, pincode, order_date, qty}."""
    from . import return_risk as rr
    if request.method != "POST":
        return JsonResponse({"error": "POST request required"}, status=405)
    try:
        data = json.loads(request.body.decode("utf-8")) if request.body else request.POST
        if data.get("price_before") in (None, ""):
            return JsonResponse({"status": "error", "message": "price_before is required"}, status=400)
        return JsonResponse({"status": "success", "model": "return_risk_model.joblib",
                             "prediction": rr.predict_one(data)})
    except FileNotFoundError as exc:
        return JsonResponse({"status": "error", "message": str(exc)}, status=503)
    except Exception as exc:
        return JsonResponse({"status": "error", "message": str(exc)}, status=400)
