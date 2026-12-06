from datetime import datetime
from os import replace

from accounts.models import Account

from .models import Vehicle


def validate_odometer_entry(
    vehicle: Vehicle, mileage: int, recorded_at: datetime
) -> list[tuple[str, str]]:
    """Validate a new odometer reading against the vehicle's mileage history.

    Check chronological consistency, duplicate timestamps and the initial
    mileage when no previous readings exist. Return a list of field-specific
    validation errors for use by forms and views.
    """

    errors = _validate_adjacent_mileage(vehicle, mileage, recorded_at)

    entries = vehicle.odometer_entries

    if entries.filter(recorded_at=recorded_at).exists():
        errors.append(
            (
                "recorded_at",
                "An odometer entry already exists for this date and time.",
            )
        )

    if not entries.exists() and mileage < vehicle.current_mileage:
        errors.append(
            ("mileage", "Mileage cannot be lower than the existing vehicle mileage.")
        )
    return errors


def _validate_adjacent_mileage(
    vehicle: Vehicle,
    mileage: int,
    recorded_at: datetime,
) -> list[tuple[str, str]]:
    """Validate the mileage against the nearest chronological readings.

    Ensure that a new reading does not contradict the previous
    or subsequent entry in the vehicle's odometer history.
    """

    errors: list[tuple[str, str]] = []

    entries = vehicle.odometer_entries

    previous_entry = (
        entries.filter(recorded_at__lt=recorded_at)
        .order_by("-recorded_at", "-pk")
        .first()
    )

    next_entry = (
        entries.filter(recorded_at__gt=recorded_at)
        .order_by("recorded_at", "pk")
        .first()
    )

    if previous_entry is not None and mileage < previous_entry.mileage:
        errors.append(("mileage", "Mileage cannot be lower than the previous one."))

    if next_entry is not None and mileage > next_entry.mileage:
        errors.append(("mileage", "Mileage cannot be higher than the next one."))

    return errors


def normalize_vin(vin: str) -> str:

    vin = vin.strip().upper()

    return vin


def normalize_registration_number(registration_number: str) -> str:
    normalized_registration_number = (
        registration_number.strip().upper().replace("-", "").replace(" ", "")
    )
    return normalized_registration_number


def validate_unique_vin(
    vin: str,
    owner: Account,
    vehicle_pk: int | None = None,
) -> bool:

    if not vin:
        return True

    vin_exists = (
        Vehicle.objects.filter(
            owner=owner,
            vin__iexact=vin,
        )
        .exclude(
            pk=vehicle_pk,
        )
        .exists()
    )

    return not vin_exists


def validate_unique_registration_number(
    registration_number: str,
    owner: Account,
    vehicle_pk: int | None = None,
) -> bool:

    if not registration_number:
        return True

    registration_number_exists = (
        Vehicle.objects.filter(
            owner=owner,
            registration_number__iexact=registration_number,
        )
        .exclude(
            pk=vehicle_pk,
        )
        .exists()
    )

    return not registration_number_exists
