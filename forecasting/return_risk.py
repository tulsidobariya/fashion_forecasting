"""
Return / cancellation risk model for Flipkart orders.

- build_features(df)       raw Flipkart "Sales Report" rows -> model features
- train_from_report(path)  trains logistic regression on mature orders, saves joblib
- score_report(df)         adds a return_risk column to a Flipkart report
- predict_one(dict)        score a single order typed into the form / API

The model file lives at forecasting/ml_models/return_risk_model.joblib.
Pickled sklearn models are tied to the sklearn version that created them, so if
loading fails after you upgrade/downgrade sklearn, just retrain:
    python manage.py train_return_model path/to/flipkart_sales_report.xlsx
"""
import re
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

MODEL_PATH = Path(__file__).resolve().parent / "ml_models" / "return_risk_model.joblib"
KEY = "Order Item ID"
PRICE_AFTER = "Price after discount (Price before discount-Total discount)"
FINAL_AMT = "Final Invoice Amount (Price after discount+Shipping Charges)"
HOME_STATE = "gujarat"          # seller's dispatch state (Surat)
SALE_EVENT_END = "2026-10-10"   # last day of the Oct 2026 sale event; edit for new data
MATURE_DAYS = 10                # orders newer than (report end - N days) haven't had time to return yet

CAT = ["category", "colour", "sku_family", "order_type", "state", "pin_zone"]
NUM = ["pack3", "kw_printed", "kw_embroidered", "kw_embellished", "kw_fusion",
       "kw_party_wear", "kw_floral", "price_before", "discount", "discount_pct",
       "price_after", "qty", "seller_share_pct", "same_state", "dow", "in_sale_event"]

_COLOURS = (r"\b(Black|White|Pink|Light Blue|Blue|Light Green|Green|Red|Maroon|Orange|Yellow|"
            r"Purple|Multicolor|Brown|Beige|Grey)\b")


def _category(t):
    t = t.lower()
    if "lehenga" in t: return "lehenga"
    if "kurta" in t: return "kurta_set"
    if "dress" in t: return "dress"
    return "other"


def _colour(t):
    m = re.search(_COLOURS, t)
    return m.group(1) if m else "unknown"


def _sku_family(s):
    s = str(s).replace('"', "").replace("SKU:", "").strip()
    s = re.sub(r"[\s\.]*\d+[A-Za-z]?\.*$", "", s).strip()
    return s or "unknown"


def _clean_columns(df):
    df = df.copy()
    df.columns = [str(c).strip() for c in df.columns]
    return df


def build_features(d):
    """d: DataFrame with Flipkart report column names (Sale rows)."""
    d = _clean_columns(d)
    title = d["Product Title/Description"].astype(str).str.replace('"', "", regex=False)
    order_date = pd.to_datetime(d["Order Date"])
    X = pd.DataFrame(index=d.index)
    X["category"] = title.map(_category)
    X["colour"] = title.map(_colour)
    X["sku_family"] = d["SKU"].map(_sku_family)
    X["pack3"] = title.str.contains("Pack of 3").astype(int)
    for w in ["Printed", "Embroidered", "Embellished", "Fusion", "Party Wear", "Floral"]:
        X["kw_" + w.lower().replace(" ", "_")] = title.str.contains(w).astype(int)
    before = pd.to_numeric(d["Price before discount"], errors="coerce")
    X["price_before"] = before
    X["discount"] = -pd.to_numeric(d["Total Discount"], errors="coerce")
    X["discount_pct"] = X["discount"] / before.replace(0, np.nan)
    X["price_after"] = pd.to_numeric(d[PRICE_AFTER], errors="coerce")
    X["qty"] = pd.to_numeric(d["Item Quantity"], errors="coerce")
    seller = pd.to_numeric(d["Seller Share"], errors="coerce") if "Seller Share" in d else np.nan
    X["seller_share_pct"] = (seller / pd.to_numeric(d["Total Discount"], errors="coerce")
                             .replace(0, np.nan)).abs()
    X["order_type"] = d["Order Type"].astype(str)
    X["state"] = d["Customer's Delivery State"].astype(str)
    pin = d["Customer's Delivery Pincode"].astype(str).str.replace(r"\.0$", "", regex=True)
    X["pin_zone"] = pin.str[:1]
    X["same_state"] = (X["state"].str.lower() == HOME_STATE).astype(int)
    X["dow"] = order_date.dt.dayofweek
    X["in_sale_event"] = (order_date <= SALE_EVENT_END).astype(int)
    return X[CAT + NUM]


def _make_pipeline():
    from sklearn.compose import ColumnTransformer
    from sklearn.impute import SimpleImputer
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import Pipeline
    from sklearn.preprocessing import OneHotEncoder, StandardScaler
    pre = ColumnTransformer([
        ("cat", OneHotEncoder(handle_unknown="ignore", min_frequency=15), CAT),
        ("num", Pipeline([("fill", SimpleImputer(strategy="median")),
                          ("sc", StandardScaler())]), NUM)])
    return Pipeline([("pre", pre), ("clf", LogisticRegression(C=0.3, max_iter=2000))])


def make_labels(raw):
    """Sale rows + 'bad' label (returned net of reversed returns, or cancelled)."""
    raw = _clean_columns(raw)
    sales = raw[raw["Event Type"] == "Sale"].drop_duplicates(KEY).set_index(KEY)
    ev = raw.groupby([KEY, "Event Sub Type"]).size().unstack(fill_value=0)
    for c in ["Return", "Return Cancellation", "Cancellation"]:
        if c not in ev:
            ev[c] = 0
    ev = ev[["Return", "Return Cancellation", "Cancellation"]]
    sales = sales.join(ev.add_prefix("n_"))
    n = sales[["n_Return", "n_Return Cancellation", "n_Cancellation"]].fillna(0)
    sales["bad"] = (((n["n_Return"] - n["n_Return Cancellation"]) > 0)
                    | (n["n_Cancellation"] > 0)).astype(int)
    sales["Order Date"] = pd.to_datetime(sales["Order Date"])
    return sales


def train_from_report(path, save=True):
    """Train on a Flipkart sales report (.xlsx/.csv). Returns metadata dict."""
    from sklearn.metrics import roc_auc_score
    from sklearn.model_selection import GroupKFold

    raw = pd.read_csv(path) if str(path).lower().endswith(".csv") else \
        pd.read_excel(path, sheet_name="Sales Report")
    sales = make_labels(raw)
    cutoff = sales["Order Date"].max() - pd.Timedelta(days=MATURE_DAYS)
    mature = sales["Order Date"] <= cutoff
    sales = sales[mature]
    X, y = build_features(sales), sales["bad"]
    if len(X) < 300 or y.nunique() < 2:
        raise ValueError(f"Not enough mature orders to train ({len(X)}); need at least 300.")

    aucs = []
    for tr, te in GroupKFold(5).split(X, y, sales["Order ID"]):
        m = _make_pipeline().fit(X.iloc[tr], y.iloc[tr])
        aucs.append(roc_auc_score(y.iloc[te], m.predict_proba(X.iloc[te])[:, 1]))
    model = _make_pipeline().fit(X, y)
    bounds = {c: (float(X[c].quantile(0.01)), float(X[c].quantile(0.99)))
              for c in ["price_before", "discount", "discount_pct", "price_after", "qty", "seller_share_pct"]}
    meta = {"trained_rows": int(len(X)), "base_return_rate": round(float(y.mean()), 3),
            "cv_auc": round(float(np.mean(aucs)), 3), "cv_auc_std": round(float(np.std(aucs)), 3),
            "orders_up_to": str(cutoff.date())}
    if save:
        MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump({"model": model, "meta": meta, "bounds": bounds}, MODEL_PATH)
        _reset_cache()
    return meta


_bundle = None


def load_bundle():
    global _bundle
    if _bundle is None:
        if not MODEL_PATH.exists():
            raise FileNotFoundError(
                "return_risk_model.joblib not found. Run: python manage.py train_return_model <report.xlsx>")
        _bundle = joblib.load(MODEL_PATH)
    return _bundle


def _reset_cache():
    global _bundle
    _bundle = None


def _clip(X, bounds):
    """Clip numeric inputs to the 1st-99th percentile seen in training so one odd value
    (e.g. a price 3x higher than anything sold) cannot push the score to an extreme."""
    X = X.copy()
    flags = []
    for c, (lo, hi) in bounds.items():
        if c in X:
            out = ((X[c] < lo) | (X[c] > hi)).fillna(False)
            if out.any():
                flags.append(c)
            X[c] = X[c].clip(lo, hi)
    return X, flags


def risk_band(p):
    if p >= 0.60: return "High", "danger"
    if p >= 0.45: return "Medium", "warning"
    return "Low", "success"


def score_report(df):
    """Return DataFrame of Sale rows with return_risk (0-1) and band."""
    df = _clean_columns(df)
    df = df[df["Event Type"] == "Sale"].drop_duplicates(KEY)
    bundle = load_bundle()
    X, _ = _clip(build_features(df), bundle.get("bounds", {}))
    p = bundle["model"].predict_proba(X)[:, 1]
    out = pd.DataFrame({
        "Order ID": df["Order ID"].values,
        "Order Item ID": df[KEY].values,
        "SKU": df["SKU"].values,
        "Order Type": df["Order Type"].values,
        "State": df["Customer's Delivery State"].values,
        "Amount": df[FINAL_AMT].values if FINAL_AMT in df else np.nan,
        "return_risk": np.round(p, 3),
    })
    out["risk_band"] = [risk_band(v)[0] for v in out["return_risk"]]
    return out.sort_values("return_risk", ascending=False)


def predict_one(data):
    """data keys: title, sku, price_before, discount, order_type, state, pincode,
    order_date (YYYY-MM-DD), qty. Missing optional fields fall back to sensible defaults."""
    price_before = float(data["price_before"])
    discount = float(data.get("discount", 0) or 0)
    row = {
        "Product Title/Description": data.get("title") or data.get("sku", ""),
        "SKU": data.get("sku", ""),
        "Price before discount": price_before,
        "Total Discount": -abs(discount),
        PRICE_AFTER: price_before - abs(discount),
        "Item Quantity": float(data.get("qty", 1) or 1),
        "Seller Share": np.nan,
        "Order Type": data.get("order_type", "Postpaid"),
        "Customer's Delivery State": data.get("state", ""),
        "Customer's Delivery Pincode": str(data.get("pincode", "") or ""),
        "Order Date": data.get("order_date") or pd.Timestamp.today().strftime("%Y-%m-%d"),
    }
    bundle = load_bundle()
    X, flags = _clip(build_features(pd.DataFrame([row])), bundle.get("bounds", {}))
    p = float(bundle["model"].predict_proba(X)[:, 1][0])
    band, badge = risk_band(p)
    return {"return_risk": round(p, 3), "risk_pct": round(p * 100, 1),
            "band": band, "badge_class": badge, "model_cv_auc": bundle["meta"]["cv_auc"],
            "out_of_range_fields": flags}
