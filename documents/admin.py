from datetime import timedelta

from django.contrib import admin
from django.http import HttpRequest
from django.utils import timezone
from unfold.admin import ModelAdmin

from common.mixins import SuperuserOnlyAdminMixin
from documents.models import VehicleDocument


@admin.register(VehicleDocument)
class VehicleDocumentAdmin(SuperuserOnlyAdminMixin, ModelAdmin):
    """Provide read-only administration of vehicle documents."""

    list_display = (
        "vehicle",
        "document_type",
        "expires_on",
        "document_status",
        "notifications_enabled",
    )

    list_filter = (
        "document_type",
        "expires_on",
        "notifications_enabled",
        "vehicle__brand",
    )

    search_fields = (
        "vehicle__brand",
        "vehicle__model",
        "vehicle__owner__username",
        "vehicle__owner__email",
        "notes",
    )

    ordering = ("expires_on",)

    list_select_related = (
        "vehicle",
        "vehicle__owner",
    )

    readonly_fields = (
        "vehicle",
        "document_type",
        "expires_on",
        "reminder_days_before",
        "notes",
        "notifications_enabled",
        "created_at",
    )

    actions = None

    @admin.display(description="Status")
    def document_status(self, obj: VehicleDocument):
        """Return the current vehicle document expiration status."""

        if obj.is_expired:
            return "Expired"

        if obj.expires_on == timezone.localdate():
            return "Expires today"

        if obj.expires_on <= timezone.localdate() + timedelta(days=7):
            return "Expiring soon"

        return "Valid"

    def has_add_permission(self, request: HttpRequest) -> bool:
        """Prevent administrative creation of vehicle documents."""

        return False

    def has_change_permission(
        self, request: HttpRequest, obj: VehicleDocument | None = None
    ) -> bool:
        """Prevent administrative modification of vehicle documents."""

        return False

    def has_delete_permission(
        self, request: HttpRequest, obj: VehicleDocument | None = None
    ) -> bool:
        """Prevent administrative deletion of vehicle documents."""

        return False
