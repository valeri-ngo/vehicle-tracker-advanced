from django.contrib import admin
from django.forms import ModelForm
from django.http import HttpRequest
from unfold.admin import ModelAdmin

from common.mixins import SuperuserOnlyAdminMixin

from .forms import VehicleAdminForm
from .models import OdometerEntry, Vehicle


@admin.register(Vehicle)
class VehicleAdmin(SuperuserOnlyAdminMixin, ModelAdmin):
    """Configure the administrative interface for registered vehicles."""

    form = VehicleAdminForm

    list_display = (
        "brand",
        "model",
        "year",
        "registration_number",
        "owner",
        "current_mileage",
        "created_at",
    )

    list_filter = (
        "brand",
        "year",
        "created_at",
    )

    search_fields = (
        "brand",
        "model",
        "registration_number",
        "vin",
        "owner__username",
        "owner__email",
    )

    ordering = ("-created_at",)

    list_select_related = ("owner",)

    readonly_fields = (
        "current_mileage",
        "created_at",
    )

    autocomplete_fields = ("owner",)

    def get_readonly_fields(
        self, request: HttpRequest, obj: Vehicle | None = None
    ) -> tuple[str, ...]:
        """Prevent ownership changes after vehicle creation."""

        readonly_fields = tuple(super().get_readonly_fields(request, obj))

        if obj is not None:
            readonly_fields += ("owner",)

        return readonly_fields

    def save_model(
        self, request: HttpRequest, obj: Vehicle, form: ModelForm, change: bool
    ) -> None:
        """Save vehicle details without overwriting the current mileage."""

        if not change:
            super().save_model(request, obj, form, change)
            return

        allowed_fields: set[str] = {
            "brand",
            "model",
            "year",
            "registration_number",
            "vin",
        }

        update_fields: list[str] = [
            field for field in form.changed_data if field in allowed_fields
        ]

        if update_fields:
            obj.save(update_fields=update_fields)


@admin.register(OdometerEntry)
class OdometerEntryAdmin(SuperuserOnlyAdminMixin, ModelAdmin):
    """Provide read-only administration of vehicle odometer history."""

    list_display = (
        "vehicle",
        "mileage",
        "recorded_at",
        "created_at",
    )

    list_filter = (
        "recorded_at",
        "created_at",
        "vehicle__brand",
    )

    search_fields = (
        "vehicle__brand",
        "vehicle__model",
        "vehicle__owner__username",
        "vehicle__owner__email",
    )

    ordering = ("-recorded_at",)

    list_select_related = ("vehicle",)

    readonly_fields = (
        "vehicle",
        "mileage",
        "recorded_at",
        "created_at",
    )

    def has_add_permission(self, request: HttpRequest) -> bool:
        """Prevent administrative creation of odometer entries."""

        return False

    def has_change_permission(
        self, request: HttpRequest, obj: OdometerEntry | None = None
    ) -> bool:
        """Prevent administrative modification of odometer entries."""

        return False

    def has_delete_permission(
        self, request: HttpRequest, obj: OdometerEntry | None = None
    ) -> bool:
        """Prevent administrative deletion of odometer entries."""

        return False
