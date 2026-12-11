from django.core.management.base import BaseCommand, CommandError

from ml_engine.train import train_from_uci_path


class Command(BaseCommand):
    help = "Train spam detection model from a UCI SMS dataset file (txt/tsv or zip)."

    def add_arguments(self, parser):
        parser.add_argument("--dataset", type=str, required=True, help="Path to UCI SMS file or zip")

    def handle(self, *args, **options):
        dataset_path = options["dataset"]
        try:
            metadata = train_from_uci_path(dataset_path)
        except Exception as e:
            raise CommandError(f"Training failed: {e}")
        self.stdout.write(self.style.SUCCESS("Training complete."))
        self.stdout.write(f"Model version: {metadata.get('model_version')}")
        self.stdout.write(f"Algorithm: {metadata.get('algorithm_name')}")
        self.stdout.write(f"Test metrics: {metadata.get('test_metrics')}")
