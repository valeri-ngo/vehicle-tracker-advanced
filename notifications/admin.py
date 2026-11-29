from django.contrib import admin
from django.http import HttpRequest
from unfold.admin import ModelAdmin

from common.mixins import SuperuserOnlyAdminMixin
from notifications.models import Notification


@admin.register(Notification)
class NotificationAdmin(SuperuserOnlyAdminMixin, ModelAdmin):
    """Provide read-only administration of system notifications."""

    list_display = (
        "title",
        "recipient",
        "notification_type",
        "is_read",
        "created_at",
    )

    list_filter = (
        "notification_type",
        "is_read",
        "created_at",
    )

    search_fields = (
        "title",
        "message",
        "recipient__username",
        "recipient__email",
    )

    ordering = ("-created_at",)

    list_select_related = ("recipient",)

    readonly_fields = (
        "recipient",
        "notification_type",
        "title",
        "message",
        "document",
        "maintenance_schedule",
        "deduplication_key",
        "is_read",
        "created_at",
        "updated_at",
    )

    actions = None

    def has_add_permission(self, request: HttpRequest) -> bool:
        """Prevent administrative creation of notifications."""

        return False

    def has_change_permission(
        self, request: HttpRequest, obj: Notification | None = None
    ) -> bool:
        """Prevent administrative modification of notifications."""

        return False

    def has_delete_permission(
        self, request: HttpRequest, obj: Notification | None = None
    ) -> bool:
        """Prevent administrative deletion of notifications."""

        return False
