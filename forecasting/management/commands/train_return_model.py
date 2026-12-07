from django.core.management.base import BaseCommand, CommandError

from forecasting.return_risk import train_from_report, MODEL_PATH


class Command(BaseCommand):
    help = "Train the return-risk model from a Flipkart Sales Report (.xlsx or .csv)."

    def add_arguments(self, parser):
        parser.add_argument("report", help="Path to the Flipkart sales report (.xlsx/.csv)")

    def handle(self, *args, **opts):
        try:
            meta = train_from_report(opts["report"])
        except Exception as exc:
            raise CommandError(str(exc))
        self.stdout.write(self.style.SUCCESS(f"Saved {MODEL_PATH}"))
        for k, v in meta.items():
            self.stdout.write(f"  {k}: {v}")
