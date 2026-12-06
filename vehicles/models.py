from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator, RegexValidator
from django.db import models
from django.db.models.functions import Lower
from django.utils import timezone

from common.basic_models import CreatedAtModel


def get_current_year() -> int:
    """Return the current year in the active timezone."""

    current_year = timezone.localdate().year

    return current_year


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

    year = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1800), MaxValueValidator(get_current_year)],
    )

    registration_number = models.CharField(
        max_length=20,
        blank=True,
        default="",
        verbose_name="Registration number",
        validators=[
            RegexValidator(
                regex=r"\A[A-ZА-Я0-9 -]{1,20}\Z",
                message="Registration number contains invalid characters.",
            )
        ],
    )

    vin = models.CharField(
        max_length=17,
        blank=True,
        default="",
        verbose_name="VIN",
        validators=[
            RegexValidator(
                regex=r"\A[A-HJ-NPR-Z0-9]{17}\Z",
                message="VIN must contain exactly 17 characters and cannot include I, O or Q",
            )
        ],
    )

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

    class Meta(CreatedAtModel.Meta):
        constraints = (
            models.UniqueConstraint(
                Lower("registration_number"),
                "owner",
                condition=~models.Q(registration_number=""),
                name="unique_vehicle_registration_per_owner",
            ),
            models.UniqueConstraint(
                Lower("vin"),
                "owner",
                condition=~models.Q(vin=""),
                name="unique_vehicle_vin_per_owner",
            ),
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
