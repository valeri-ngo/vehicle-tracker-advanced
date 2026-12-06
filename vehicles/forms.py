from datetime import datetime
from typing import Any

from django import forms
from django.utils import timezone

from accounts.models import Account
from catalog.models import VehicleBrand, VehicleEngine, VehicleGeneration, VehicleModel
from common.quotas import get_subscription_limit

from .models import OdometerEntry, Vehicle
from .validators import (
    normalize_registration_number,
    normalize_vin,
    validate_odometer_entry,
    validate_unique_registration_number,
    validate_unique_vin,
)


class VehicleIdentityForm(forms.ModelForm):
    """Provide shared vehicle identification fields and catalog selection."""

    entry_mode = forms.ChoiceField(
        required=False,
        choices=[
            ("catalog", "Select from catalog"),
            ("manual", "Enter manually"),
        ],
        initial="manual",
    )

    catalog_brand = forms.ModelChoiceField(
        required=False,
        queryset=VehicleBrand.objects.all(),
        label="Brand",
    )

    catalog_model = forms.ModelChoiceField(
        required=False,
        queryset=VehicleModel.objects.none(),
        label="Model",
    )

    catalog_generation = forms.ModelChoiceField(
        required=False,
        queryset=VehicleGeneration.objects.none(),
        label="Generation",
    )

    catalog_engine = forms.ModelChoiceField(
        required=False,
        queryset=VehicleEngine.objects.none(),
        label="Engine",
    )

    class Meta:
        model = Vehicle
        fields = (
            "brand",
            "model",
            "year",
            "registration_number",
            "vin",
            "catalog_engine",
        )

    def __init__(self, *args: Any, user: Account, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self.user = user

        self.fields["brand"].required = False
        self.fields["model"].required = False

        if self.is_bound:
            entry_mode = self.data.get("entry_mode") or "manual"

            data = self.data.copy()

            if entry_mode == "manual":
                data.pop("catalog_brand", None)
                data.pop("catalog_model", None)
                data.pop("catalog_generation", None)
                data.pop("catalog_engine", None)

            elif entry_mode == "catalog":
                data.pop("brand", None)
                data.pop("model", None)

            self.data = data

            brand_id = self.data.get("catalog_brand")
            model_id = self.data.get("catalog_model")
            generation_id = self.data.get("catalog_generation")

            try:
                brand_id = int(brand_id)

            except (TypeError, ValueError):
                brand_id = None

            try:
                model_id = int(model_id)

            except (TypeError, ValueError):
                model_id = None

            try:
                generation_id = int(generation_id)

            except (TypeError, ValueError):
                generation_id = None

            if brand_id is not None and brand_id > 0:
                self.fields["catalog_model"].queryset = VehicleModel.objects.filter(
                    brand_id=brand_id,
                )

            if (brand_id is not None and model_id is not None) and (
                brand_id > 0 and model_id > 0
            ):
                self.fields[
                    "catalog_generation"
                ].queryset = VehicleGeneration.objects.filter(
                    model_id=model_id,
                    model__brand_id=brand_id,
                )

            if (
                brand_id is not None
                and model_id is not None
                and generation_id is not None
            ) and (brand_id > 0 and model_id > 0 and generation_id > 0):
                self.fields["catalog_engine"].queryset = VehicleEngine.objects.filter(
                    generation_id=generation_id,
                    generation__model_id=model_id,
                    generation__model__brand_id=brand_id,
                )

        else:
            if (
                self.instance.pk is not None
                and self.instance.catalog_engine_id is not None
            ):
                engine = self.instance.catalog_engine
                generation = engine.generation
                model = generation.model
                brand = model.brand

                self.initial["entry_mode"] = "catalog"
                self.initial["catalog_brand"] = brand.pk
                self.initial["catalog_model"] = model.pk
                self.initial["catalog_generation"] = generation.pk
                self.initial["catalog_engine"] = engine.pk

                self.fields["catalog_model"].queryset = VehicleModel.objects.filter(
                    brand_id=brand.pk,
                )

                self.fields[
                    "catalog_generation"
                ].queryset = VehicleGeneration.objects.filter(
                    model__brand_id=brand.pk,
                    model_id=model.pk,
                )

                self.fields["catalog_engine"].queryset = VehicleEngine.objects.filter(
                    generation_id=generation.pk,
                    generation__model_id=model.pk,
                    generation__model__brand_id=brand.pk,
                )

    def clean_vin(self) -> str:
        vin = normalize_vin(self.cleaned_data["vin"])

        if not validate_unique_vin(vin, self.user, self.instance.pk):
            raise forms.ValidationError(
                "A vehicle with this VIN already exists in your account."
            )

        return vin

    def clean_registration_number(self) -> str:
        registration_number = normalize_registration_number(
            self.cleaned_data["registration_number"]
        )

        if not validate_unique_registration_number(
            registration_number, self.user, self.instance.pk
        ):
            raise forms.ValidationError(
                "A vehicle with this registration number already exists in your account."
            )

        return registration_number

    def clean(self) -> dict[str, Any]:
        cleaned_data = super().clean()

        entry_mode = cleaned_data.get("entry_mode") or "manual"

        brand = cleaned_data.get("brand")
        model = cleaned_data.get("model")
        year = cleaned_data.get("year")

        if entry_mode == "manual":
            if not brand:
                self.add_error("brand", "Please enter a vehicle brand.")
            if not model:
                self.add_error("model", "Please enter a vehicle model.")

            cleaned_data["catalog_engine"] = None

        elif entry_mode == "catalog":
            catalog_brand = cleaned_data.get("catalog_brand")
            catalog_model = cleaned_data.get("catalog_model")
            catalog_generation = cleaned_data.get("catalog_generation")
            catalog_engine = cleaned_data.get("catalog_engine")

            if not catalog_brand:
                self.add_error("catalog_brand", "Please select a vehicle brand.")

            if not catalog_model:
                self.add_error("catalog_model", "Please select a vehicle model.")

            if not catalog_generation:
                self.add_error(
                    "catalog_generation", "Please select a vehicle generation."
                )

            if not catalog_engine:
                self.add_error("catalog_engine", "Please select a vehicle engine.")

            if (
                catalog_brand
                and catalog_generation
                and catalog_engine
                and catalog_model
            ):
                cleaned_data["brand"] = catalog_brand.name
                cleaned_data["model"] = catalog_model.name

                if year is not None:
                    if (
                        catalog_generation.year_start is not None
                        and catalog_generation.year_start > year
                    ):
                        self.add_error(
                            "year",
                            "The year cannot be earlier than the generation's start year.",
                        )

                    if (
                        catalog_generation.year_end is not None
                        and catalog_generation.year_end < year
                    ):
                        self.add_error(
                            "year",
                            "The year cannot be later than the generation's end year.",
                        )

        return cleaned_data


class VehicleCreateForm(VehicleIdentityForm):
    """Handle the registration of a new vehicle.

    Allow the user to provide vehicle details and an initial mileage
    reading when adding a vehicle to their account.
    """

    class Meta(VehicleIdentityForm.Meta):
        fields = VehicleIdentityForm.Meta.fields + ("current_mileage",)


class VehicleUpdateForm(VehicleIdentityForm):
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
            "registration_number",
            "vin",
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

    def _get_owner(self) -> Account | None:
        if self.instance.pk is not None:
            return self.instance.owner

        return self.cleaned_data.get("owner")

    def clean_vin(self) -> str:
        vin = normalize_vin(self.cleaned_data["vin"])
        owner = self._get_owner()

        if owner is None:
            return vin

        if not validate_unique_vin(vin, owner, self.instance.pk):
            raise forms.ValidationError(
                "A vehicle with that VIN already exists for the selected owner."
            )

        return vin

    def clean_registration_number(self) -> str:
        registration_number = normalize_registration_number(
            self.cleaned_data["registration_number"]
        )
        owner = self._get_owner()

        if owner is None:
            return registration_number

        if not validate_unique_registration_number(
            registration_number, owner, self.instance.pk
        ):
            raise forms.ValidationError(
                "A vehicle with that registration number already exists."
            )

        return registration_number
