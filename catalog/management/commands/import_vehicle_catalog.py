import sqlite3
from contextlib import closing
from pathlib import Path

from django.core.management import BaseCommand
from django.core.management.base import CommandError
from django.db import DatabaseError, transaction

from catalog.models import VehicleBrand, VehicleEngine, VehicleGeneration, VehicleModel


class Command(BaseCommand):
    def add_arguments(self, parser):
        parser.add_argument(
            "source", type=str, help="Path to the source SQLite database."
        )

    def handle(self, *args, **options):
        source_path = Path(options["source"]).expanduser().resolve()

        if not source_path.is_file():
            raise CommandError("The source database file does not exist.")

        self.stdout.write(str(source_path))

        source_uri = f"{source_path.as_uri()}?mode=ro"

        try:
            with closing(sqlite3.connect(source_uri, uri=True)) as connection:
                connection.row_factory = sqlite3.Row
                self.stdout.write(
                    self.style.SUCCESS("Successfully connected to the vehicle catalog.")
                )

                with transaction.atomic():
                    brand_mapping = self._import_brands(connection)
                    model_mapping = self._import_models(connection, brand_mapping)
                    generation_mapping = self._import_generations(
                        connection, model_mapping
                    )
                    self._import_engines(connection, generation_mapping)

        except (sqlite3.Error, DatabaseError, KeyError) as exc:
            raise CommandError(f"Vehicle catalog import failed: {exc}") from exc

        self.stdout.write(self.style.SUCCESS("Vehicle catalog imported successfully."))

    def _import_brands(self, connection: sqlite3.Connection) -> dict[int, int]:
        """Import vehicle brands and map source IDs to database IDs."""

        rows = connection.execute(
            """
            SELECT
                id,
                name,
                "group",
                country
            FROM makes
            ORDER BY id;
            """
        ).fetchall()

        brands = []

        for row in rows:
            brand = VehicleBrand(
                source_id=row["id"],
                name=row["name"],
                group=row["group"],
                country=row["country"],
            )

            brands.append(brand)

        self.stdout.write(f"Prepared {len(brands)} vehicle brands.")

        VehicleBrand.objects.bulk_create(
            brands,
            batch_size=1000,
            ignore_conflicts=True,
        )

        return dict(VehicleBrand.objects.values_list("source_id", "pk"))

    def _import_models(
        self,
        connection: sqlite3.Connection,
        brand_mapping: dict[int, int],
    ) -> dict[int, int]:
        """Import vehicle models and map source IDs to database IDs."""

        rows = connection.execute(
            """SELECT
                   id,
                   make_id,
                   name,
                   year_start,
                   year_end
               FROM models
               ORDER BY id;
            """
        ).fetchall()

        models = []

        for row in rows:
            model = VehicleModel(
                source_id=row["id"],
                brand_id=brand_mapping[row["make_id"]],
                name=row["name"],
                year_start=row["year_start"],
                year_end=row["year_end"],
            )

            models.append(model)

        self.stdout.write(f"Prepared {len(models)} vehicle models.")

        VehicleModel.objects.bulk_create(
            models,
            batch_size=1000,
            ignore_conflicts=True,
        )

        return dict(VehicleModel.objects.values_list("source_id", "pk"))

    def _import_generations(
        self,
        connection: sqlite3.Connection,
        model_mapping: dict[int, int],
    ) -> dict[int, int]:
        """Import vehicle generations and map source IDs to database IDs."""

        rows = connection.execute(
            """
            SELECT
                id,
                model_id,
                name,
                year_start,
                year_end,
                body_type
            FROM generations ORDER BY id;
            """
        ).fetchall()

        generations = []

        for row in rows:
            generation = VehicleGeneration(
                source_id=row["id"],
                model_id=model_mapping[row["model_id"]],
                name=row["name"],
                year_start=row["year_start"],
                year_end=row["year_end"],
                body_type=row["body_type"],
            )

            generations.append(generation)

        self.stdout.write(f"Prepared {len(generations)} vehicle generations.")

        VehicleGeneration.objects.bulk_create(
            generations,
            batch_size=1000,
            ignore_conflicts=True,
        )

        return dict(VehicleGeneration.objects.values_list("source_id", "pk"))

    def _import_engines(
        self, connection: sqlite3.Connection, generation_mapping: dict[int, int]
    ) -> None:
        """Import engine variants and normalize technical specifications."""

        rows = connection.execute(
            """
            SELECT
                id,
                generation_id,
                label,
                fuel_type,
                cylinders,
                displacement_cc,
                power_hp,
                torque_nm,
                transmission,
                drivetrain
            FROM engines
            ORDER BY id;
            """
        )

        engines = []

        for row in rows:
            cylinders = row["cylinders"]
            displacement_cc = row["displacement_cc"]
            power_hp = row["power_hp"]
            torque_nm = row["torque_nm"]

            if cylinders is not None and cylinders > 16:
                cylinders = None

            if displacement_cc is not None:
                displacement_cc = round(displacement_cc)

            if power_hp is not None and power_hp > 3000:
                power_hp = None

            if torque_nm is not None and torque_nm > 5000:
                torque_nm = None

            engine = VehicleEngine(
                source_id=row["id"],
                generation_id=generation_mapping[row["generation_id"]],
                label=row["label"],
                fuel_type=row["fuel_type"],
                cylinders=cylinders,
                displacement_cc=displacement_cc,
                power_hp=power_hp,
                torque_nm=torque_nm,
                transmission=row["transmission"],
                drivetrain=row["drivetrain"],
            )

            engines.append(engine)

        self.stdout.write(f"Prepared {len(engines)} engines.")

        VehicleEngine.objects.bulk_create(
            engines,
            batch_size=1000,
            ignore_conflicts=True,
        )
