from datetime import datetime
from typing import Any

from django import forms
from django.utils import timezone

from accounts.models import Account
from common.quotas import get_subscription_limit

from .models import OdometerEntry, Vehicle
from .validators import validate_odometer_entry


class VehicleCreateForm(forms.ModelForm):
    """Handle the registration of a new vehicle.

    Allow the user to provide vehicle details and an initial mileage
    reading when adding a vehicle to their account.
    """

    class Meta:
        model = Vehicle
        fields = (
            "brand",
            "model",
            "year",
            "current_mileage",
        )


class VehicleUpdateForm(forms.ModelForm):
    """Allow users to update the identification details of an existing vehicle.

    Display the current mileage as a disabled field while restricting mileage
    updates to the odometer history.
    """

    display_mileage = forms.IntegerField(
        label="Current mileage (km)",
        disabled=True,
        required=False,
        help_text="Mileage can only be updated through the odometer history.",
    )

    class Meta:
        model = Vehicle
        fields = (
            "brand",
            "model",
            "year",
        )

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        """Initialize the form with the vehicle's current mileage for display."""

        super().__init__(*args, **kwargs)

        if self.instance.pk is not None:
            self.initial["display_mileage"] = self.instance.current_mileage


class OdometerEntryForm(forms.ModelForm):
    """Handle the submission of odometer readings for a specific vehicle.

    Reject future timestamps and validate mileage against the existing
    odometer history to maintain chronological consistency.
    """

    class Meta:
        model = OdometerEntry
        fields = (
            "mileage",
            "recorded_at",
        )

    def __init__(self, *args: Any, vehicle: Vehicle, **kwargs: Any) -> None:
        """Initialize the form with the vehicle used for mileage validation."""

        super().__init__(*args, **kwargs)
        self.vehicle = vehicle

    def clean_recorded_at(self) -> datetime:
        """Validate the recording timestamp and reject future dates."""

        recorded_at = self.cleaned_data["recorded_at"]

        if recorded_at > timezone.now():
            raise forms.ValidationError("The recorded date cannot be in the future.")

        return recorded_at

    def clean(self) -> dict[str, Any]:
        """Validate the submitted mileage against the vehicle's odometer history.

        Skip chronological validation if either required field has failed
        field-level validation. Attach any detected errors to the relevant fields.
        """

        cleaned_data = super().clean() or self.cleaned_data

        mileage = cleaned_data.get("mileage")
        recorded_at = cleaned_data.get("recorded_at")

        if mileage is None or recorded_at is None:
            return cleaned_data

        errors = validate_odometer_entry(
            vehicle=self.vehicle,
            mileage=mileage,
            recorded_at=recorded_at,
        )

        for field, message in errors:
            self.add_error(field, message)

        return cleaned_data


class VehicleAdminForm(forms.ModelForm):
    """Validate administrative vehicle registration against the owner's subscription quota."""

    class Meta:
        model = Vehicle
        fields = (
            "owner",
            "brand",
            "model",
            "year",
        )

    def clean_owner(self) -> Account:
        """Validate the vehicle quota of the selected owner."""

        owner: Account = self.cleaned_data["owner"]

        owner = Account.objects.select_for_update().get(pk=owner.pk)
        limit: int | None = get_subscription_limit(owner, "vehicles")

        if limit is None:
            return owner

        vehicle_count: int = owner.vehicles.count()

        if vehicle_count >= limit:
            raise forms.ValidationError(
                "The selected owner has reached the vehicle limit of their plan."
            )

        return owner
