import os
import logging
from pathlib import Path
from urllib.parse import quote

import numpy as np
from django.conf import settings
from django.templatetags.static import static

logger = logging.getLogger(__name__)

# Ensure KERAS_HOME points to a writable local directory inside scratch
BASE_DIR = Path(__file__).resolve().parent.parent
ML_MODELS_DIR = Path(__file__).resolve().parent / "ml_models"
LOCAL_KERAS_DIR = BASE_DIR / ".keras"
LOCAL_KERAS_DIR.mkdir(parents=True, exist_ok=True)
os.environ.setdefault("KERAS_HOME", str(LOCAL_KERAS_DIR))

# Default location used when none is given (must be a key of LOCATIONS)
DEFAULT_LOCATION = "Gujarat"

# Feature Mappings matching fashionsales.h5 training
DESIGN_TYPES = {
    "Kurta": 0,
    "Saree": 1,
    "baby": 2,
}

FABRICS = {
    "Banarasi Silk": 0,
    "Chiffon": 1,
    "Cotton": 2,
    "Cotton Silk": 3,
    "Georgette": 4,
    "Kanjivaram Silk": 5,
    "Khadi": 6,
    "Linen": 7,
    "Rayon": 8,
    "Silk": 9,
    "Silk Blend": 10,
    "Patola": 11,
}

COLORS = {
    "Beige": 0,
    "Gold": 1,
    "Maroon": 2,
    "Mustard": 3,
    "Navy Blue": 4,
    "Off White": 5,
    "Orange": 6,
    "Pastel Green": 7,
    "Peach": 8,
    "Pink": 9,
    "Red": 10,
    "Royal Blue": 11,
    "Sky Blue": 12,
    "White": 13,
    "Yellow": 14,
}

PATTERNS = {
    "Bandhani": 0,
    "Block Print": 1,
    "Brocade": 2,
    "Chikankari": 3,
    "Embroidered": 4,
    "Floral": 5,
    "Handloom": 6,
    "Plain": 7,
    "Printed": 8,
    "Sequin": 9,
    "Temple Border": 10,
    "Zari": 11,
}

LOCATIONS = {
    "Andhra Pradesh": 1,
    "Arunachal Pradesh": 2,
    "Assam": 3,
    "Bihar": 4,
    "Chhattisgarh": 5,
    "Goa": 6,
    "Gujarat": 7,
    "Haryana": 8,
    "Himachal Pradesh": 9,
    "Jharkhand": 10,
    "Karnataka": 11,
    "Kerala": 12,
    "Madhya Pradesh": 13,
    "Maharashtra": 14,
    "Manipur": 15,
    "Meghalaya": 16,
    "Mizoram": 17,
    "Nagaland": 18,
    "Odisha": 19,
    "Punjab": 20,
    "Rajasthan": 21,
    "Sikkim": 22,
    "Tamil Nadu": 23,
    "Telangana": 24,
    "Tripura": 25,
    "Uttar Pradesh": 26,
    "Uttarakhand": 27,
    "West Bengal": 28,
}

FESTIVALS = {
    "Akshaya Tritiya": {"idx": 0, "strength": 2, "flag": 1},
    "Eid / Gudi Padwa": {"idx": 1, "strength": 2, "flag": 1},
    "Ganesh Chaturthi": {"idx": 2, "strength": 2, "flag": 1},
    "Holi": {"idx": 3, "strength": 2, "flag": 1},
    "Makar Sankranti": {"idx": 4, "strength": 1, "flag": 1},
    "Navratri / Diwali": {"idx": 5, "strength": 3, "flag": 1},
    "Raksha Bandhan": {"idx": 6, "strength": 2, "flag": 1},
    "Wedding Season": {"idx": 7, "strength": 3, "flag": 1},
    "Regular Month / None": {"idx": 8, "strength": 0, "flag": 0},
}

SEASONS = {
    "Monsoon": 0,
    "Post-Monsoon": 1,
    "Summer": 2,
    "Winter": 3,
    "autom": 4,
}

SKU_CATALOG = [
    {
        "sku": "SKU001",
        "name": "Royal Banarasi Silk Saree",
        "design_type": "Saree",
        "fabric": "Silk",
        "color": "Red",
        "pattern": "Zari",
        "price": 4999,
        "image_file": "images/SKU001.jpg",
        "final_image": "1767861041_e1.jpeg",
        "image_index": 0,
        "last_month_sales": 331,
        "avg_monthly_sales": 61,
        "description": "Exquisite bridal red pure silk saree adorned with intricate traditional gold zari work."
    },
    {
        "sku": "SKU002",
        "name": "Pastel Floral Summer Saree",
        "design_type": "Saree",
        "fabric": "Cotton",
        "color": "Pastel Green",
        "pattern": "Floral",
        "price": 1799,
        "image_file": "images/SKU002.jpg",
        "final_image": "wyellow.jpeg",
        "image_index": 1,
        "last_month_sales": 465,
        "avg_monthly_sales": 83,
        "description": "Breathable pastel green pure cotton saree with soothing floral prints for daily and casual wear."
    },
    {
        "sku": "SKU003",
        "name": "Navy Blue Printed Georgette Saree",
        "design_type": "Saree",
        "fabric": "Georgette",
        "color": "Navy Blue",
        "pattern": "Printed",
        "price": 2499,
        "image_file": "images/SKU003.jpg",
        "final_image": "wred.jpeg",
        "image_index": 2,
        "last_month_sales": 489,
        "avg_monthly_sales": 80,
        "description": "Flowing navy blue lightweight georgette saree with contemporary abstract printed motifs."
    },
    {
        "sku": "SKU004",
        "name": "Maroon Heritage Brocade Saree",
        "design_type": "Saree",
        "fabric": "Banarasi Silk",
        "color": "Maroon",
        "pattern": "Brocade",
        "price": 7999,
        "image_file": "images/SKU004.jpg",
        "final_image": "wedding 1.jpeg",
        "image_index": 3,
        "last_month_sales": 452,
        "avg_monthly_sales": 72,
        "description": "Heavily woven Banarasi silk saree in majestic maroon with luxurious brocade detailing."
    },
    {
        "sku": "SKU005",
        "name": "Peach Embroidered Party Saree",
        "design_type": "Saree",
        "fabric": "Chiffon",
        "color": "Peach",
        "pattern": "Embroidered",
        "price": 2899,
        "image_file": "images/SKU005.jpg",
        "final_image": "wblue.jpeg",
        "image_index": 4,
        "last_month_sales": 398,
        "avg_monthly_sales": 61,
        "description": "Graceful peach chiffon saree adorned with delicate thread embroidery along the border."
    },
    {
        "sku": "SKU006",
        "name": "Yellow Block Print Saree",
        "design_type": "Saree",
        "fabric": "Cotton",
        "color": "Yellow",
        "pattern": "Block Print",
        "price": 1599,
        "image_file": "images/SKU006.jpg",
        "final_image": "Kurta.jpeg",
        "image_index": 5,
        "last_month_sales": 776,
        "avg_monthly_sales": 100,
        "description": "Vibrant sunny yellow pure cotton saree crafted with authentic hand-block printed patterns."
    },
    {
        "sku": "SKU007",
        "name": "Royal Blue Kanjivaram Zari Saree",
        "design_type": "Saree",
        "fabric": "Kanjivaram Silk",
        "color": "Royal Blue",
        "pattern": "Zari",
        "price": 8999,
        "image_file": "images/SKU007.jpg",
        "final_image": "bandni sky.jpeg",
        "image_index": 6,
        "last_month_sales": 381,
        "avg_monthly_sales": 51,
        "description": "Opulent royal blue South Indian Kanjivaram silk saree with authentic heavy zari palla."
    },
    {
        "sku": "SKU008",
        "name": "Earthy Beige Pure Linen Saree",
        "design_type": "Saree",
        "fabric": "Linen",
        "color": "Beige",
        "pattern": "Plain",
        "price": 2199,
        "image_file": "images/SKU008.jpg",
        "final_image": "anarkali.jpeg",
        "image_index": 7,
        "last_month_sales": 774,
        "avg_monthly_sales": 109,
        "description": "Minimalist premium organic linen saree with a refined plain weave and sleek contrasting selvedge."
    },
    {
        "sku": "SKU009",
        "name": "Pink Shimmer Sequin Saree",
        "design_type": "Saree",
        "fabric": "Georgette",
        "color": "Pink",
        "pattern": "Sequin",
        "price": 3299,
        "image_file": "images/SKU009.jpg",
        "final_image": "cus.jpeg",
        "image_index": 8,
        "last_month_sales": 647,
        "avg_monthly_sales": 90,
        "description": "Sparkling festive baby pink georgette saree covered with dazzling micro-sequin embellishments."
    },
    {
        "sku": "SKU010",
        "name": "Mustard Temple Border Cotton Silk",
        "design_type": "Saree",
        "fabric": "Cotton Silk",
        "color": "Mustard",
        "pattern": "Temple Border",
        "price": 2699,
        "image_file": "images/SKU010.jpg",
        "final_image": "download.jpeg",
        "image_index": 9,
        "last_month_sales": 491,
        "avg_monthly_sales": 63,
        "description": "Traditional mustard cotton silk blend saree highlighting auspicious temple border architecture."
    },
    {
        "sku": "SKU011",
        "name": "Mustard Block Print Daily Kurta",
        "design_type": "Kurta",
        "fabric": "Cotton",
        "color": "Mustard",
        "pattern": "Block Print",
        "price": 1299,
        "image_file": "images/SKU011.jpg",
        "final_image": "download (4).jpeg",
        "image_index": 10,
        "last_month_sales": 890,
        "avg_monthly_sales": 106,
        "description": "Straight-cut cotton ethnic kurta featuring handcrafted geometric block prints."
    },
    {
        "sku": "SKU012",
        "name": "White Chikankari Rayon Kurta",
        "design_type": "Kurta",
        "fabric": "Rayon",
        "color": "White",
        "pattern": "Chikankari",
        "price": 1599,
        "image_file": "images/SKU012.jpg",
        "final_image": "download (3).jpeg",
        "image_index": 11,
        "last_month_sales": 1279,
        "avg_monthly_sales": 154,
        "description": "Classic Lucknowi Chikankari needlework on ultra-soft pure white rayon fabric."
    },
    {
        "sku": "SKU013",
        "name": "Pink Embroidered Festive Kurta",
        "design_type": "Kurta",
        "fabric": "Silk Blend",
        "color": "Pink",
        "pattern": "Embroidered",
        "price": 2199,
        "image_file": "images/SKU013.jpg",
        "final_image": "download (2).jpeg",
        "image_index": 12,
        "last_month_sales": 413,
        "avg_monthly_sales": 65,
        "description": "Lustrous silk blend festive kurta in deep pink with rich thread and mirror yoke embroidery."
    },
    {
        "sku": "SKU014",
        "name": "Sky Blue Casual Linen Kurta",
        "design_type": "Kurta",
        "fabric": "Linen",
        "color": "Sky Blue",
        "pattern": "Plain",
        "price": 1499,
        "image_file": "images/SKU014.jpg",
        "final_image": "1772211381_sherwani.jpeg",
        "image_index": 13,
        "last_month_sales": 837,
        "avg_monthly_sales": 125,
        "description": "Smart mandarin collar plain sky blue linen kurta designed for effortless all-day comfort."
    },
    {
        "sku": "SKU015",
        "name": "Pastel Green Floral Cotton Kurta",
        "design_type": "Kurta",
        "fabric": "Cotton",
        "color": "Pastel Green",
        "pattern": "Floral",
        "price": 1199,
        "image_file": "images/SKU015.jpg",
        "final_image": "1767880388_s1.jpeg",
        "image_index": 14,
        "last_month_sales": 668,
        "avg_monthly_sales": 103,
        "description": "Refreshing floral printed cotton A-line kurta in subtle pastel green shades."
    },
    {
        "sku": "SKU016",
        "name": "Maroon Zari Evening Kurta",
        "design_type": "Kurta",
        "fabric": "Georgette",
        "color": "Maroon",
        "pattern": "Zari",
        "price": 2799,
        "image_file": "images/SKU016.jpg",
        "final_image": "masu.jpeg",
        "image_index": 15,
        "last_month_sales": 312,
        "avg_monthly_sales": 53,
        "description": "Deep maroon partywear georgette kurta finished with metallic gold zari motifs."
    },
    {
        "sku": "SKU017",
        "name": "Navy Blue Printed Rayon Kurta",
        "design_type": "Kurta",
        "fabric": "Rayon",
        "color": "Navy Blue",
        "pattern": "Printed",
        "price": 999,
        "image_file": "images/SKU017.jpg",
        "final_image": "pant1.jpeg",
        "image_index": 16,
        "last_month_sales": 1595,
        "avg_monthly_sales": 211,
        "description": "High-volume top seller: budget-friendly navy blue printed rayon straight kurta."
    },
    {
        "sku": "SKU018",
        "name": "Off White Handloom Khadi Kurta",
        "design_type": "Kurta",
        "fabric": "Khadi",
        "color": "Off White",
        "pattern": "Handloom",
        "price": 1399,
        "image_file": "images/SKU018.jpg",
        "final_image": "pant2.jpeg",
        "image_index": 17,
        "last_month_sales": 638,
        "avg_monthly_sales": 91,
        "description": "Eco-friendly natural off-white handspun khadi kurta with wooden button accents."
    },
    {
        "sku": "SKU019",
        "name": "Gold Brocade Silk Wedding Kurta",
        "design_type": "Kurta",
        "fabric": "Silk",
        "color": "Gold",
        "pattern": "Brocade",
        "price": 3499,
        "image_file": "images/SKU019.jpg",
        "final_image": "pant3.jpeg",
        "image_index": 18,
        "last_month_sales": 384,
        "avg_monthly_sales": 58,
        "description": "Royal celebratory gold pure silk brocade kurta designed for grand festivities and weddings."
    },
    {
        "sku": "SKU020",
        "name": "Orange Bandhani Kids Ethnic Set",
        "design_type": "baby",
        "fabric": "Cotton",
        "color": "Orange",
        "pattern": "Bandhani",
        "price": 1699,
        "image_file": "images/SKU020.jpg",
        "final_image": "k.jpeg",
        "image_index": 19,
        "last_month_sales": 514,
        "avg_monthly_sales": 79,
        "description": "Adorable traditional Rajasthani bandhani tie-dye kids/baby ethnic outfit set in cheerful orange."
    }
]

# Quick lookup by SKU
SKU_MAP = {item["sku"]: item for item in SKU_CATALOG}


def register_new_sku_in_catalog(item_dict):
    """Dynamically register a new SKU into runtime SKU_CATALOG and SKU_MAP."""
    global SKU_CATALOG, SKU_MAP
    sku_code = item_dict.get("sku")
    existing = [i for i in SKU_CATALOG if i["sku"] == sku_code]
    if existing:
        existing[0].update(item_dict)
    else:
        SKU_CATALOG.append(item_dict)
    SKU_MAP[sku_code] = item_dict
    return item_dict


def _image_url(filename):
    """Return a URL for the garment image: media upload if it exists, else static."""
    if not filename:
        return ""
    media_path = Path(settings.MEDIA_ROOT) / "designs" / filename
    if media_path.exists():
        return f"{settings.MEDIA_URL}designs/{quote(filename)}"
    return static(f"images/{filename}")  # static() already URL-encodes the path


def _sku_model_to_dict(obj, fallback_idx=0):
    """Convert a SKUItem ORM instance to the standard catalog dictionary format."""
    image_name = obj.image_filename or "1767861041_e1.jpeg"
    return {
        "sku": obj.sku,
        "name": obj.name,
        "design_type": obj.design_type,
        "fabric": obj.fabric,
        "color": obj.color,
        "pattern": obj.pattern,
        "price": obj.price_inr,
        "image_file": f"images/{obj.sku}.jpg",
        "final_image": image_name,
        "image_url": _image_url(image_name),
        "image_index": obj.image_index if obj.image_index is not None else fallback_idx % 20,
        "last_month_sales": obj.last_month_sales or 0,
        "avg_monthly_sales": obj.avg_monthly_sales or 0.0,
        "is_new_design": bool(obj.is_new_design or (obj.last_month_sales or 0) <= 0),
        "latest_forecast_units": obj.latest_forecast_units or 0,
        "latest_estimated_revenue": obj.latest_estimated_revenue or 0.0,
        "latest_growth_pct": obj.latest_growth_pct or 0.0,
        "latest_demand_level": obj.latest_demand_level or "",
        "description": obj.description or "",
    }

def ensure_catalog_seeded_in_db():
    """Ensure base SKU_CATALOG items exist in SQL SKUItem table when DB is empty."""
    try:
        from .models import SKUItem
        if SKUItem.objects.exists():
            return
        for item in SKU_CATALOG:
            SKUItem.objects.get_or_create(
                sku=item["sku"],
                defaults={
                    "name": item["name"],
                    "design_type": item["design_type"],
                    "fabric": item["fabric"],
                    "color": item["color"],
                    "pattern": item["pattern"],
                    "price_inr": item["price"],
                    "image_filename": item.get("final_image", ""),
                    "image_index": item.get("image_index", 0),
                    "last_month_sales": item.get("last_month_sales", 0),
                    "avg_monthly_sales": item.get("avg_monthly_sales", 0.0),
                    "is_new_design": False,
                    "description": item.get("description", ""),
                }
            )
    except Exception as e:
        logger.debug(f"Skipping DB catalog auto-seed: {e}")


def get_catalog_items():
    """Fetch all SKU items live from SQL database (real-time), falling back to SKU_CATALOG."""
    try:
        from .models import SKUItem
        ensure_catalog_seeded_in_db()
        db_items = list(SKUItem.objects.all().order_by("sku"))
        if db_items:
            return [_sku_model_to_dict(obj, idx) for idx, obj in enumerate(db_items)]
    except Exception as e:
        # Use warning (not debug) so a hidden failure here is visible in the console
        logger.warning(f"Falling back to in-memory SKU_CATALOG: {e}")

    items = [dict(item) for item in SKU_CATALOG]
    for it in items:
        it["image_url"] = _image_url(it.get("final_image"))
    return items


def get_catalog_map():
    """Return SKU -> metadata dict fetched live from SQL database."""
    return {item["sku"]: item for item in get_catalog_items()}


def get_sku_item(sku_code):
    """Fetch a single SKU item live from SQL database, falling back to SKU_MAP."""
    if not sku_code:
        return None
    try:
        from .models import SKUItem
        obj = SKUItem.objects.filter(sku=sku_code).first()
        if obj:
            return _sku_model_to_dict(obj)
    except Exception as e:
        logger.warning(f"DB lookup failed for {sku_code}: {e}")
    return SKU_MAP.get(sku_code)


def get_next_available_sku():
    """Returns next SKU code like SKU021 checking both SQL DB and runtime catalog."""
    existing_nums = []
    for item in get_catalog_items():
        code = item.get("sku", "")
        if code.startswith("SKU"):
            try:
                existing_nums.append(int(code.replace("SKU", "")))
            except ValueError:
                pass
    next_num = max(existing_nums, default=20) + 1
    return f"SKU{next_num:03d}"


def estimate_baseline_from_attributes(
    design_type: str,
    fabric: str,
    color: str,
    pattern: str,
    price_inr: float = None,
):
    """
    Estimate baseline monthly sales (units) for a new/custom design without historical
    last-month sales using SQL catalog data matched on design_type, fabric, color, and pattern.
    """
    items = [item for item in get_catalog_items() if (item.get("last_month_sales") or 0) > 0]
    if not items:
        items = [item for item in SKU_CATALOG if (item.get("last_month_sales") or 0) > 0]

    if not items:
        return 350, {"method": "default_fallback", "matched_skus": 0}

    # Exact 4-attribute match check
    exact_matches = [
        it for it in items
        if it["design_type"] == design_type
        and it["fabric"] == fabric
        and it["color"] == color
        and it["pattern"] == pattern
    ]
    if exact_matches:
        exact_avg = sum(it["last_month_sales"] for it in exact_matches) / len(exact_matches)
        est_units = max(1, int(round(exact_avg)))
        return est_units, {
            "method": "exact_4_attribute_match",
            "matched_skus": len(exact_matches),
            "estimated_units": est_units,
            "design_type": design_type,
            "fabric": fabric,
            "color": color,
            "pattern": pattern,
        }

    # Attribute-level historical averages from SQL catalog
    def _attr_avg(field, val, default_val):
        matches = [it["last_month_sales"] for it in items if it.get(field) == val]
        return (sum(matches) / len(matches)) if matches else default_val

    overall_avg = sum(it["last_month_sales"] for it in items) / len(items)
    dt_avg = _attr_avg("design_type", design_type, overall_avg)
    fab_avg = _attr_avg("fabric", fabric, dt_avg)
    col_avg = _attr_avg("color", color, dt_avg)
    pat_avg = _attr_avg("pattern", pattern, dt_avg)

    attribute_blend = (0.35 * dt_avg) + (0.25 * fab_avg) + (0.20 * col_avg) + (0.20 * pat_avg)

    # Similarity-weighted average across historical SKUs
    weighted_sum = 0.0
    total_weight = 0.0
    matched_count = 0
    for it in items:
        score = 0.0
        if it.get("design_type") == design_type:
            score += 4.0
        if it.get("fabric") == fabric:
            score += 3.0
        if it.get("color") == color:
            score += 2.0
        if it.get("pattern") == pattern:
            score += 2.0
        if score > 0:
            matched_count += 1
            w = score ** 2
            weighted_sum += w * float(it["last_month_sales"])
            total_weight += w

    if total_weight > 0:
        sim_avg = weighted_sum / total_weight
        blended = (0.55 * sim_avg) + (0.45 * attribute_blend)
    else:
        blended = attribute_blend

    est_units = max(1, int(round(blended)))
    return est_units, {
        "method": "attribute_similarity_blend",
        "matched_skus": matched_count,
        "estimated_units": est_units,
        "design_type_avg": round(dt_avg, 1),
        "fabric_avg": round(fab_avg, 1),
        "color_avg": round(col_avg, 1),
        "pattern_avg": round(pat_avg, 1),
    }


def classify_demand_from_growth(growth_pct: float):
    """
    Classify demand level from growth percentage:
      - growth_pct < 0          -> Low
      - 0 <= growth_pct <= 3.5  -> Moderate
      - 3.5 < growth_pct <= 6.5 -> Average
      - growth_pct > 6.5        -> High
    Always returns a 3-tuple: (level, bootstrap badge class, recommendation text).
    """
    if growth_pct < 0:
        return (
            "Low",
            "warning",
            "Negative growth projected. Avoid excess inventory accumulation and consider promotional campaigns."
        )
    elif growth_pct <= 3.5:
        return (
            "Moderate",
            "primary",
            "Steady moderate growth (0% to 3.5%) projected. Maintain normal manufacturing run and stable warehouse stock."
        )
    elif growth_pct <= 6.5:
        return (
            "Average",
            "info",
            "Healthy average growth (3.6% to 6.5%) anticipated. Keep adequate safety stock and monitor regional trends."
        )
    else:
        return (
            "High",
            "danger",
            "High growth (>6.5%) expected! Increase production batch and optimize supply buffer."
        )


_CACHED_MODEL = None


def get_model():
    """Load and cache the trained Keras model from fashionsales.h5 and fashionsales.json."""
    global _CACHED_MODEL
    if _CACHED_MODEL is not None:
        return _CACHED_MODEL

    json_path = ML_MODELS_DIR / "fashionsales.json"
    h5_path = ML_MODELS_DIR / "fashionsales.h5"

    missing = [str(p) for p in (json_path, h5_path) if not p.exists()]
    if missing:
        # No machine-specific fallback (it used to point at D:/pro, which only exists on one PC).
        msg = ("Keras model files not found: " + ", ".join(missing) +
               ". Commit forecasting/ml_models/fashionsales.json and fashionsales.h5 to the repo "
               "(check .gitignore) and redeploy.")
        logger.error(msg)
        raise RuntimeError(msg)

    try:
        import keras
        with open(json_path, "r", encoding="utf-8") as f:
            model = keras.models.model_from_json(f.read())
        model.load_weights(str(h5_path))
        _CACHED_MODEL = model
        logger.info("Successfully loaded Fashion Sales Keras model.")
        return _CACHED_MODEL
    except Exception as e:
        logger.error(f"Error loading model from {h5_path}: {e}")
        raise RuntimeError(f"Failed to load Keras model: {e}")


def predict_sales(
    last_month_qun: float = None,
    design_type: str = "Saree",
    fabric: str = "Silk",
    color: str = "Red",
    pattern: str = "Zari",
    price_inr: float = 3499,
    image_index: int = 0,
    location: str = DEFAULT_LOCATION,
    festival_name: str = "Wedding Season",
    season: str = "Winter",
    avg_temp_c: float = 24.0,
    rainfall_mm: float = 10.0,
    festival_flag: int = None,
    festival_strength: int = None,
):
    """
    Run inference on the 15 input features matching the exact training shape:
    [last_month_qun, Design_Type, Fabric, Color, Pattern, Price_INR, Image_File,
     final_image, next_month_Location, next_month_Festival_Flag, next_month_Festival_Name,
     next_month_Festival_Strength, next_month_Season, next_month_Avg_Temp_C, next_month_Rainfall_mm]
    When last_month_qun is None or <= 0 (e.g., new design or custom forecast), baseline sales are
    estimated from (design_type, fabric, color, pattern) in the SQL catalog.
    """
    model = get_model()

    baseline_estimated = False
    baseline_info = None
    if last_month_qun is None or float(last_month_qun) <= 0:
        effective_last_month_qun, baseline_info = estimate_baseline_from_attributes(
            design_type=design_type,
            fabric=fabric,
            color=color,
            pattern=pattern,
            price_inr=price_inr,
        )
        baseline_estimated = True
    else:
        effective_last_month_qun = float(last_month_qun)

    # Encode categorical features
    dt_code = DESIGN_TYPES.get(design_type, 1)
    fab_code = FABRICS.get(fabric, 2)
    col_code = COLORS.get(color, 10)
    pat_code = PATTERNS.get(pattern, 11)
    loc_code = LOCATIONS.get(location, LOCATIONS[DEFAULT_LOCATION])

    fest_meta = FESTIVALS.get(festival_name, FESTIVALS["Regular Month / None"])
    fest_code = fest_meta["idx"]
    if festival_flag is None:
        festival_flag = fest_meta["flag"]
    if festival_strength is None:
        festival_strength = fest_meta["strength"]

    season_code = SEASONS.get(season, 3)

    img_code = int(image_index) % 20

    features = np.array(
        [[
            float(effective_last_month_qun),
            float(dt_code),
            float(fab_code),
            float(col_code),
            float(pat_code),
            float(price_inr),
            float(img_code),
            float(img_code),
            float(loc_code),
            float(festival_flag),
            float(fest_code),
            float(festival_strength),
            float(season_code),
            float(avg_temp_c),
            float(rainfall_mm),
        ]],
        dtype=np.float32,
    )

    raw_prediction = model.predict(features, verbose=0)
    pred_val = float(raw_prediction[0][0])
    forecasted_units = max(0, int(round(pred_val)))
    estimated_revenue = int(round(forecasted_units * float(price_inr)))

    growth_pct = 0.0
    if effective_last_month_qun > 0:
        growth_pct = round(((forecasted_units - effective_last_month_qun) / effective_last_month_qun) * 100.0, 1)

    demand_level, badge_class, recommendation = classify_demand_from_growth(growth_pct)

    return {
        "forecasted_units": forecasted_units,
        "raw_prediction": round(pred_val, 2),
        "estimated_revenue_inr": estimated_revenue,
        "last_month_qun": int(round(effective_last_month_qun)),
        "baseline_estimated": baseline_estimated,
        "baseline_info": baseline_info,
        "growth_pct": growth_pct,
        "demand_level": demand_level,
        "badge_class": badge_class,
        "recommendation": recommendation,
        "encoded_features": {
            "last_month_qun": float(effective_last_month_qun),
            "design_type": (design_type, dt_code),
            "fabric": (fabric, fab_code),
            "color": (color, col_code),
            "pattern": (pattern, pat_code),
            "price_inr": float(price_inr),
            "image_code": img_code,
            "location": (location, loc_code),
            "festival_flag": festival_flag,
            "festival_name": (festival_name, fest_code),
            "festival_strength": festival_strength,
            "season": (season, season_code),
            "avg_temp_c": avg_temp_c,
            "rainfall_mm": rainfall_mm,
        }
    }


def predict_catalog_for_condition(location=DEFAULT_LOCATION, festival_name="Wedding Season", season="Winter", avg_temp_c=22.0, rainfall_mm=5.0):
    """Forecast next month sales for all catalog SKUs fetched live from SQL DB."""
    results = []
    total_units = 0
    total_revenue = 0

    for item in get_catalog_items():
        raw_last_sales = item.get("last_month_sales") or 0
        res = predict_sales(
            last_month_qun=raw_last_sales if raw_last_sales > 0 else None,
            design_type=item["design_type"],
            fabric=item["fabric"],
            color=item["color"],
            pattern=item["pattern"],
            price_inr=item["price"],
            image_index=item.get("image_index", 0),
            location=location,
            festival_name=festival_name,
            season=season,
            avg_temp_c=avg_temp_c,
            rainfall_mm=rainfall_mm,
        )
        total_units += res["forecasted_units"]
        total_revenue += res["estimated_revenue_inr"]

        combined = dict(item)
        combined.update(res)
        # New designs have no real sales history, so growth/demand vs the
        # estimated baseline is not meaningful.
        if res["baseline_estimated"]:
            combined["demand_level"] = "New Design"
            combined["badge_class"] = "secondary"
            combined["recommendation"] = (
                "New design with no sales history. Forecast is estimated from similar designs."
            )
        results.append(combined)  # only ONE append per SKU

    results.sort(key=lambda x: x["forecasted_units"], reverse=True)

    return {
        "catalog_results": results,
        "total_units": total_units,
        "total_revenue": total_revenue,
        "top_sku": results[0] if results else None,
        "condition": {
            "location": location,
            "festival_name": festival_name,
            "season": season,
            "avg_temp_c": avg_temp_c,
            "rainfall_mm": rainfall_mm,
        }
    }
