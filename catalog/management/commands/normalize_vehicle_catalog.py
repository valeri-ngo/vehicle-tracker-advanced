import re
from typing import ClassVar

from django.core.management.base import BaseCommand
from django.db import transaction

from catalog.models import VehicleModel


class Command(BaseCommand):
    help = "Normalize vehicle catalog model names."

    AUDI_MODEL_NAMES: ClassVar[dict[str, str]] = {
        "80 Avant RS2": "RS 2 Avant",
        "80 Avant S2": "S2 Avant",
        "RS5 Avant": "RS 5 Avant",
        "RS6 Avant": "RS 6 Avant",
        "RS5": "RS 5",
        "RS6": "RS 6",
        "RS7": "RS 7",
        "RS3": "RS 3",
        "RS4": "RS 4",
        "A4 Allroad": "A4 allroad",
        "100/ 200": "100 / 200",
        "100/ 200 Avant": "100 / 200 Avant",
        "80/ 90": "80 / 90",
        "80/ 90 Avant": "80 / 90 Avant",
    }

    def add_arguments(self, parser):
        """Register command-line arguments."""
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Preview changes without modifying the database.",
        )

    @classmethod
    def normalize_name(cls, brand_name: str, model_name: str) -> str:
        """Normalize a model name using manufacturer-specific rules."""
        name = " ".join(model_name.split())

        if brand_name == "Audi":
            name = cls.AUDI_MODEL_NAMES.get(name, name)

        elif brand_name == "Mercedes-Benz":
            name = re.sub(
                r"^MERCEDES[\s-]+BENZ\s+",
                "",
                name,
                flags=re.IGNORECASE,
            )

            name = re.sub(
                r"\b([A-Z])-Klasse\b",
                r"\1-Class",
                name,
                flags=re.IGNORECASE,
            )

        return name

    def handle(self, *args, **options):
        """Preview or persist normalized model names."""
        dry_run = options["dry_run"]

        models = VehicleModel.objects.select_related("brand").order_by("pk")

        pending_updates = []
        skipped = 0
        unchanged = 0

        occupied_names = {(model.brand_id, model.name.casefold()) for model in models}

        max_length = VehicleModel._meta.get_field("name").max_length

        for model in models:
            original_name = model.name

            normalized_name = self.normalize_name(
                model.brand.name,
                original_name,
            )

            if original_name == normalized_name:
                unchanged += 1
                continue

            if not normalized_name or (
                max_length is not None and len(normalized_name) > max_length
            ):
                skipped += 1

                self.stdout.write(
                    self.style.WARNING(f"Invalid name skipped: {original_name}")
                )
                continue

            old_key = (model.brand_id, original_name.casefold())
            new_key = (model.brand_id, normalized_name.casefold())

            if new_key != old_key and new_key in occupied_names:
                skipped += 1

                self.stdout.write(
                    self.style.WARNING(
                        f"Potential duplicate skipped: "
                        f"{model.brand.name} | "
                        f"{original_name} -> {normalized_name}"
                    )
                )
                continue

            occupied_names.add(new_key)

            self.stdout.write(
                f"{model.brand.name} | {original_name} -> {normalized_name}"
            )

            model.name = normalized_name
            pending_updates.append(model)

        if not dry_run:
            with transaction.atomic():
                VehicleModel.objects.bulk_update(
                    pending_updates,
                    ["name"],
                    batch_size=500,
                )

        self.stdout.write("")
        self.stdout.write("-" * 60)

        self.stdout.write(f"Scanned:   {len(models)}")
        self.stdout.write(f"Unchanged: {unchanged}")
        self.stdout.write(f"Skipped:   {skipped}")
        self.stdout.write(f"Changes:   {len(pending_updates)}")

        if dry_run:
            self.stdout.write(
                self.style.WARNING("Dry run completed. No database changes were made.")
            )
        else:
            self.stdout.write(self.style.SUCCESS("Catalog normalization completed."))
