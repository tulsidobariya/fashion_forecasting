from django.core.management.base import BaseCommand
from forecasting.models import SKUItem
from forecasting.predictor import SKU_CATALOG


class Command(BaseCommand):
    help = "Seed database with 20 fashion garment catalog SKUs."

    def handle(self, *args, **options):
        created_count = 0
        updated_count = 0

        for item in SKU_CATALOG:
            obj, created = SKUItem.objects.update_or_create(
                sku=item["sku"],
                defaults={
                    "name": item["name"],
                    "design_type": item["design_type"],
                    "fabric": item["fabric"],
                    "color": item["color"],
                    "pattern": item["pattern"],
                    "price_inr": item["price"],
                    "image_filename": item["final_image"],
                    "image_index": item["image_index"],
                    "last_month_sales": item["last_month_sales"],
                    "avg_monthly_sales": item["avg_monthly_sales"],
                    "description": item.get("description", ""),
                }
            )
            if created:
                created_count += 1
            else:
                updated_count += 1

        self.stdout.write(self.style.SUCCESS(
            f"Successfully seeded SKUs: {created_count} created, {updated_count} updated."
        ))
