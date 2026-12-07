# FashionSales AI - Fashion Demand Forecasting Django Application

An enterprise-grade Django web application powered by a trained Keras Neural Network (`fashionsales.h5`) for predicting monthly sales demand for sarees, kurtas, and festive ethnic garments.

---

## 🌟 Key Features

1. **SKU Demand Forecaster (`/forecast/sku/`)**:
   - Dynamic Garment Selector across 20 preloaded fashion SKUs.
   - Live client-side specification preview (fabric, pattern, color, price, recent monthly sales, and authentic garment photography).
   - Regional & Environmental inputs (Surat, Mumbai, Delhi, Ahmedabad, Jaipur).
   - Cultural festival multiplier (Wedding Season, Diwali/Navratri, Eid, Holi, etc.).
   - Climate parameters (seasonal temperature & monthly rainfall).
   - Generates: Projected Sales Units, Expected INR Revenue, Growth % vs prior month, Demand Badge (High/Moderate/Average/Low), and actionable AI inventory recommendations.

2. **Custom Garment Forecaster (`/forecast/custom/`)**:
   - Simulate and forecast demand for brand-new fashion styles, prospective fabrics, custom colorways, and retail price points before starting production.

3. **Batch Catalog Forecasting (`/forecast/catalog/`)**:
   - Simultaneously projects monthly demand across all 20 catalog SKUs under customizable regional/festival conditions.
   - Aggregate portfolio KPIs: Total projected units, Gross expected revenue, Top-selling SKU.
   - Garment category filtering (Sarees, Kurtas, Baby/Kids).
   - 1-Click CSV export of forecasting tables for supply chain & procurement teams.

4. **Visual Analytics Dashboard (`/analytics/`)**:
   - Interactive Chart.js graphs displaying:
     - Garment category demand breakdown (Doughnut chart)
     - Regional sales volume distribution across 5 Indian retail markets (Bar chart)
     - Fabric popularity breakdown across 11 textile types (Horizontal bar chart)

5. **Deep Learning Model Specs & Inspection (`/model-info/`)**:
   - Detailed layer topology of `fashionsales.h5` (Keras Sequential: Dense 64 -> Dense 32 -> Dense 1).
   - Complete documentation of the 15 input feature dimensions.
   - Evaluation metrics: MSE loss, MAE, R² benchmarks.

6. **REST API Endpoints**:
   - `POST /api/predict/`: Accepts JSON payload with garment & environmental attributes, returns full prediction result.
   - `GET /api/catalog/`: Returns all 20 catalog SKUs with their forecasted metrics.
   - `GET /api/sku/<sku_code>/`: Returns JSON metadata for a specific SKU.

---

## 🏗️ Neural Network Architecture (`fashionsales.h5`)

The core deep learning model is loaded via Keras using the architecture in `fashionsales.json` and weights in `fashionsales.h5`:

| Layer | Type | Output Units | Activation | Trainable Parameters |
|---|---|---|---|---|
| **input_layer_4** | InputLayer | `(None, 15)` | - | 0 |
| **dense_8** | Dense | `(None, 64)` | ReLU | 1,024 |
| **dense_9** | Dense | `(None, 32)` | ReLU | 2,080 |
| **dense_10** | Dense | `(None, 1)` | Linear | 33 |

**Total Parameters:** 6,276 (24.52 KB)  
**Trained with:** Adam Optimizer, Loss = Mean Squared Error (`mse`), Metric = `mae`

### 15 Input Feature Dimensions:
1. `last_month_qun`: Prior month sales volume (float)
2. `Design_Type`: Garment category [Kurta: 0, Saree: 1, baby: 2]
3. `Fabric`: 11 fabric categories (Silk, Cotton, Georgette, Linen, Rayon, etc.)
4. `Color`: 15 color hues (Red, Maroon, Navy Blue, Pastel Green, etc.)
5. `Pattern`: 12 pattern types (Zari, Brocade, Floral, Chikankari, etc.)
6. `Price_INR`: Garment retail unit price in INR
7. `Image_File`: Garment visual asset index (0-19)
8. `final_image`: Garment catalog image code (0-19)
9. `next_month_Location`: City index [Ahmedabad: 0, Delhi: 1, Jaipur: 2, Mumbai: 3, Surat: 4]
10. `next_month_Festival_Flag`: Binary flag (1 if festival month, else 0)
11. `next_month_Festival_Name`: Cultural festival index (Diwali, Wedding Season, Eid, etc.)
12. `next_month_Festival_Strength`: Commercial impact score (0 to 3)
13. `next_month_Season`: [Monsoon: 0, Post-Monsoon: 1, Summer: 2, Winter: 3]
14. `next_month_Avg_Temp_C`: Expected regional temperature in °C
15. `next_month_Rainfall_mm`: Expected precipitation in mm

---

## 🚀 Quickstart Guide

### 1. Run the Development Server
```powershell
cd "C:\Users\tulsi\.gemini\antigravity\scratch\fashion_forecasting"
python manage.py runserver 127.0.0.1:8000
```

Open your browser at: **[http://127.0.0.1:8000/](http://127.0.0.1:8000/)**

### 2. Run Tests
```powershell
python manage.py test
```

### 3. Re-seed SKU Catalog (if needed)
```powershell
python manage.py seed_skus
```

### 4. Create Superuser (for Django Admin)
```powershell
python manage.py createsuperuser
```
Admin URL: **[http://127.0.0.1:8000/admin/](http://127.0.0.1:8000/admin/)**

---

## 🔌 API Usage Example

### Predict via cURL:
```bash
curl -X POST http://127.0.0.1:8000/api/predict/ \
  -H "Content-Type: application/json" \
  -d '{
    "sku": "SKU001",
    "last_month_qun": 540,
    "location": "Surat",
    "festival_name": "Wedding Season",
    "season": "Winter",
    "avg_temp_c": 22.0,
    "rainfall_mm": 0.0
  }'
```

### Response:
```json
{
  "status": "success",
  "model": "fashionsales.h5",
  "prediction": {
    "forecasted_units": 455,
    "raw_prediction": 455.12,
    "estimated_revenue_inr": 2274545,
    "last_month_qun": 540,
    "growth_pct": -15.7,
    "demand_level": "Moderate",
    "badge_class": "primary",
    "recommendation": "Steady solid demand projected. Maintain normal manufacturing run and stable warehouse stock."
  }
}
```
