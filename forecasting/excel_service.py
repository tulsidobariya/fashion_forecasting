import os
import logging
from datetime import datetime
from pathlib import Path
import openpyxl

logger = logging.getLogger(__name__)

# Primary Excel locations 
PRO_DIR = Path("D:/pro")
DESIGN_XLSX = PRO_DIR / "design.xlsx"
DATASET_2400_XLSX = PRO_DIR / "saree_kurta_dataset_2400_rows.xlsx"

BASE_DIR = Path(__file__).resolve().parent.parent
LOCAL_CATALOG_XLSX = BASE_DIR / "designs_catalog.xlsx"


def initialize_local_excel_if_needed(sku_catalog=None):
    """Ensure a master Excel file exists in the project directory with all catalog items."""
    if LOCAL_CATALOG_XLSX.exists():
        return str(LOCAL_CATALOG_XLSX)

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Designs_Catalog"

    # Header Row
    headers = [
        "SKU", "Design Name", "Design Type", "Fabric", "Color", 
        "Pattern", "Unit Price (INR)", "Last Month Sales", "Image File", "Date Added"
    ]
    ws.append(headers)

    # Style header row
    for col_num in range(1, len(headers) + 1):
        cell = ws.cell(row=1, column=col_num)
        cell.font = openpyxl.styles.Font(bold=True, color="FFFFFF")
        cell.fill = openpyxl.styles.PatternFill(start_color="4F46E5", end_color="4F46E5", fill_type="solid")

    if sku_catalog:
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M")
        for item in sku_catalog:
            ws.append([
                item.get("sku", ""),
                item.get("name", ""),
                item.get("design_type", ""),
                item.get("fabric", ""),
                item.get("color", ""),
                item.get("pattern", ""),
                int(item.get("price", 0)),
                int(item.get("last_month_sales", 0)),
                item.get("final_image", ""),
                now_str
            ])

    # Auto-fit column widths
    for col in ws.columns:
        max_len = max(len(str(cell.value or "")) for cell in col)
        col_letter = openpyxl.utils.get_column_letter(col[0].column)
        ws.column_dimensions[col_letter].width = max(max_len + 3, 12)

    try:
        wb.save(LOCAL_CATALOG_XLSX)
        logger.info(f"Initialized local Excel catalog at {LOCAL_CATALOG_XLSX}")
    except Exception as e:
        logger.error(f"Failed to create local Excel catalog: {e}")

    return str(LOCAL_CATALOG_XLSX)


def append_design_to_excel(
    sku: str,
    name: str,
    design_type: str,
    fabric: str,
    color: str,
    pattern: str,
    price_inr: int,
    image_filename: str = "",
    last_month_sales: int = 0
):
    r"""
    Appends the new user design into:
    1. d:\pro\design.xlsx (Sheet1)
    2. d:\pro\saree_kurta_dataset_2400_rows.xlsx (Sheet 'Design')
    3. project/designs_catalog.xlsx (Master Excel catalog)
    """
    results = {
        "files_updated": [],
        "errors": []
    }
    date_str = datetime.now().strftime("%Y-%m-%d %H:%M")

    # 1. Update d:\pro\design.xlsx
    if DESIGN_XLSX.exists():
        try:
            wb = openpyxl.load_workbook(DESIGN_XLSX)
            ws = wb.active  # Sheet1
            # Columns: SKU, Design Type, Fabric, Color, Pattern, Image File, Unit Price (INR)
            new_row = [
                sku,
                design_type,
                fabric,
                color,
                pattern,
                f"images/{sku}.jpg",
                int(price_inr)
            ]
            ws.append(new_row)
            wb.save(DESIGN_XLSX)
            results["files_updated"].append(str(DESIGN_XLSX))
            logger.info(f"Appended design {sku} to {DESIGN_XLSX}")
        except Exception as e:
            err = f"Failed to update {DESIGN_XLSX}: {e}"
            logger.error(err)
            results["errors"].append(err)
    else:
        logger.warning(f"File {DESIGN_XLSX} not found.")

    # 2. Update d:\pro\saree_kurta_dataset_2400_rows.xlsx (Sheet: Design)
    if DATASET_2400_XLSX.exists():
        try:
            wb = openpyxl.load_workbook(DATASET_2400_XLSX)
            if "Design" in wb.sheetnames:
                ws = wb["Design"]
                # Columns: SKU, Design_Type, Fabric, Color, Pattern, Price_INR, Image_File, final_image
                new_row = [
                    sku,
                    design_type,
                    fabric,
                    color,
                    pattern,
                    int(price_inr),
                    f"images/{sku}.jpg",
                    image_filename or f"{sku}.jpeg"
                ]
                ws.append(new_row)
                wb.save(DATASET_2400_XLSX)
                results["files_updated"].append(f"{DATASET_2400_XLSX} [Sheet: Design]")
                logger.info(f"Appended design {sku} to {DATASET_2400_XLSX} [Design]")
            else:
                results["errors"].append(f"'Design' sheet not found in {DATASET_2400_XLSX}")
        except Exception as e:
            err = f"Failed to update {DATASET_2400_XLSX}: {e}"
            logger.error(err)
            results["errors"].append(err)

    # 3. Update master project catalog designs_catalog.xlsx
    try:
        initialize_local_excel_if_needed()
        wb = openpyxl.load_workbook(LOCAL_CATALOG_XLSX)
        ws = wb.active
        ws.append([
            sku,
            name,
            design_type,
            fabric,
            color,
            pattern,
            int(price_inr),
            int(last_month_sales),
            image_filename or f"{sku}.jpeg",
            date_str
        ])
        wb.save(LOCAL_CATALOG_XLSX)
        results["files_updated"].append(str(LOCAL_CATALOG_XLSX))
        logger.info(f"Appended design {sku} to local catalog {LOCAL_CATALOG_XLSX}")
    except Exception as e:
        err = f"Failed to update local Excel catalog: {e}"
        logger.error(err)
        results["errors"].append(err)

    return results
