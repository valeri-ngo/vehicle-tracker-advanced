from django.conf import settings
from django.db import models
from django.utils import timezone

from common.basic_models import CreatedAtModel


class Vehicle(CreatedAtModel):
    """Represent a vehicle registered by an account.

    Store identification details, an optional catalog engine, and
    current mileage maintained through its odometer history.
    """

    owner = models.ForeignKey(
        to=settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="vehicles",
    )

    brand = models.CharField(
        max_length=50,
    )

    model = models.CharField(
        max_length=50,
    )

    year = models.PositiveSmallIntegerField()

    current_mileage = models.PositiveIntegerField(
        default=0,
    )

    catalog_engine = models.ForeignKey(
        "catalog.VehicleEngine",
        on_delete=models.PROTECT,
        related_name="vehicles",
        null=True,
        blank=True,
    )

    def __str__(self) -> str:
        return f"{self.brand} {self.model} ({self.year})"


class OdometerEntry(CreatedAtModel):
    """Represent a mileage reading recorded for a specific vehicle.

    Maintain a chronological mileage history and prevent multiple
    readings for the same vehicle at an identical timestamp.
    """

    vehicle = models.ForeignKey(
        to="Vehicle",
        on_delete=models.CASCADE,
        related_name="odometer_entries",
    )

    mileage = models.PositiveIntegerField()

    recorded_at = models.DateTimeField(
        default=timezone.now,
    )

    class Meta:
        ordering = ("-recorded_at",)
        constraints = (
            models.UniqueConstraint(
                fields=["vehicle", "recorded_at"],
                name="unique_vehicle_odometer_recorded_at",
            ),
        )

    def __str__(self) -> str:
        return f"{self.vehicle} - {self.mileage} km"
