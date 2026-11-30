from django.contrib import admin
from unfold.admin import ModelAdmin

from catalog.models import VehicleBrand, VehicleEngine, VehicleGeneration, VehicleModel
from common.mixins import ReadOnlyAdminMixin, SuperuserOnlyAdminMixin


@admin.register(VehicleBrand)
class VehicleBrandAdmin(ReadOnlyAdminMixin, SuperuserOnlyAdminMixin, ModelAdmin):
    """Provide read-only administration for vehicle brands."""

    list_display = (
        "name",
        "group",
        "country",
        "source_id",
    )

    search_fields = (
        "name",
        "group",
        "country",
    )

    list_filter = ("country",)

    ordering = ("name",)

    list_per_page = 50

    readonly_fields = (
        "source_id",
        "name",
        "group",
        "country",
    )

    actions = None


@admin.register(VehicleModel)
class VehicleModelAdmin(ReadOnlyAdminMixin, SuperuserOnlyAdminMixin, ModelAdmin):
    """Provide read-only administration for vehicle models."""

    list_display = (
        "name",
        "brand",
        "year_start",
        "year_end",
        "source_id",
    )

    search_fields = (
        "name",
        "brand__name",
    )

    list_filter = ("brand",)

    ordering = (
        "brand__name",
        "name",
    )

    list_select_related = ("brand",)

    list_per_page = 50

    readonly_fields = (
        "name",
        "brand",
        "year_start",
        "year_end",
        "source_id",
    )

    actions = None


@admin.register(VehicleGeneration)
class VehicleGenerationAdmin(ReadOnlyAdminMixin, SuperuserOnlyAdminMixin, ModelAdmin):
    """Provide read-only administration for vehicle models."""

    list_display = (
        "name",
        "model",
        "year_start",
        "year_end",
        "body_type",
        "source_id",
    )

    search_fields = (
        "name",
        "model__name",
        "model__brand__name",
    )

    list_filter = (
        "model__brand",
        "body_type",
    )

    ordering = (
        "model__brand__name",
        "model__name",
        "-year_start",
        "name",
    )

    list_select_related = ("model__brand",)

    list_per_page = 50

    readonly_fields = (
        "name",
        "model",
        "year_start",
        "year_end",
        "body_type",
        "source_id",
    )

    actions = None


@admin.register(VehicleEngine)
class VehicleEngineAdmin(ReadOnlyAdminMixin, SuperuserOnlyAdminMixin, ModelAdmin):
    """Provide read-only administration for vehicle models."""

    list_display = (
        "label",
        "generation",
        "fuel_type",
        "displacement_cc",
        "power_hp",
        "torque_nm",
        "source_id",
    )

    search_fields = (
        "label",
        "generation__name",
        "generation__model__name",
        "generation__model__brand__name",
    )

    list_filter = (
        "fuel_type",
        "generation__model__brand",
        "drivetrain",
        "transmission",
    )

    ordering = (
        "generation__model__brand__name",
        "generation__name",
        "label",
    )

    list_select_related = ("generation__model__brand",)

    list_per_page = 50

    readonly_fields = (
        "label",
        "generation",
        "fuel_type",
        "displacement_cc",
        "power_hp",
        "torque_nm",
    )

    actions = None
