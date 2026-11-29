from django.contrib import admin
from django.db.models import Exists, OuterRef, QuerySet
from django.http import HttpRequest
from unfold.admin import ModelAdmin

from common.mixins import SuperuserOnlyAdminMixin

from .forms import MaintenanceItemAdminForm
from .models import MaintenanceItem, MaintenanceSchedule, ServiceRecord


@admin.register(MaintenanceItem)
class MaintenanceItemAdmin(SuperuserOnlyAdminMixin, ModelAdmin):
    """Configure administration of maintenance checklist items."""

    form = MaintenanceItemAdminForm

    list_display = (
        "name",
        "category",
        "item_type",
        "in_use",
        "owner",
        "created_at",
    )

    list_filter = (
        "category",
        "created_at",
    )

    search_fields = (
        "name",
        "owner__username",
        "owner__email",
    )

    ordering = (
        "category",
        "name",
    )

    list_select_related = ("owner",)

    readonly_fields = (
        "owner",
        "created_at",
    )

    actions = None

    def get_queryset(self, request: HttpRequest) -> QuerySet[MaintenanceItem]:
        """Return maintenance items annotated with their usage status."""

        queryset: QuerySet[MaintenanceItem] = super().get_queryset(request)

        service_records: QuerySet[ServiceRecord] = ServiceRecord.objects.filter(
            maintenance_items=OuterRef("pk"),
        )
        maintenance_schedules: QuerySet[MaintenanceSchedule] = (
            MaintenanceSchedule.objects.filter(
                maintenance_items=OuterRef("pk"),
            )
        )

        annotated_queryset: QuerySet[MaintenanceItem] = queryset.annotate(
            has_usage=Exists(service_records) | Exists(maintenance_schedules),
        )

        return annotated_queryset

    @admin.display(description="Type")
    def item_type(self, obj: MaintenanceItem) -> str:
        """Return whether the maintenance item is standard or custom."""

        return "Standard" if obj.owner_id is None else "Custom"

    @admin.display(description="In use", boolean=True, ordering="has_usage")
    def in_use(self, obj: MaintenanceItem) -> bool:
        """Return whether the maintenance item is currently in use."""

        has_usage: bool | None = getattr(obj, "has_usage", None)

        if has_usage is None:
            return obj.is_in_use()

        return has_usage

    def has_change_permission(
        self, request: HttpRequest, obj: MaintenanceItem | None = None
    ) -> bool:
        """Allow modification of unused standard maintenance items only."""

        if not super().has_change_permission(request, obj):
            return False

        if obj is None:
            return True

        if obj.owner_id is not None:
            return False

        return not obj.is_in_use()

    def has_delete_permission(
        self, request: HttpRequest, obj: MaintenanceItem | None = None
    ) -> bool:
        """Allow deletion of unused standard maintenance items only."""

        if not super().has_delete_permission(request, obj):
            return False

        if obj is None:
            return True

        if obj.owner_id is not None:
            return False

        return not obj.is_in_use()


@admin.register(ServiceRecord)
class ServiceRecordAdmin(SuperuserOnlyAdminMixin, ModelAdmin):
    """Provide read-only administration of vehicle service records."""

    list_display = (
        "vehicle",
        "service_type",
        "service_date",
        "mileage",
        "cost",
    )

    list_filter = (
        "service_type",
        "service_date",
        "vehicle__brand",
    )

    search_fields = (
        "vehicle__brand",
        "vehicle__model",
        "vehicle__owner__username",
        "vehicle__owner__email",
        "description",
    )

    ordering = ("-service_date",)

    list_select_related = (
        "vehicle",
        "vehicle__owner",
    )

    readonly_fields = (
        "vehicle",
        "service_type",
        "description",
        "service_date",
        "mileage",
        "cost",
        "maintenance_items",
        "created_at",
    )

    actions = None

    def has_add_permission(self, request: HttpRequest) -> bool:
        """Prevent administrative creation of service records."""

        return False

    def has_change_permission(
        self, request: HttpRequest, obj: ServiceRecord | None = None
    ) -> bool:
        """Prevent administrative modification of service records."""

        return False

    def has_delete_permission(
        self, request: HttpRequest, obj: ServiceRecord | None = None
    ) -> bool:
        """Prevent administrative deletion of service records."""

        return False


@admin.register(MaintenanceSchedule)
class MaintenanceScheduleAdmin(SuperuserOnlyAdminMixin, ModelAdmin):
    """Provide read-only administration of vehicle maintenance schedules."""

    list_display = (
        "vehicle",
        "service_type",
        "due_date",
        "due_mileage",
        "schedule_status",
    )

    list_filter = (
        "service_type",
        "is_completed",
        "due_date",
        "vehicle__brand",
    )

    search_fields = (
        "vehicle__brand",
        "vehicle__model",
        "vehicle__owner__username",
        "vehicle__owner__email",
        "description",
    )

    ordering = ("-created_at",)

    list_select_related = (
        "vehicle",
        "vehicle__owner",
    )

    readonly_fields = (
        "vehicle",
        "service_type",
        "description",
        "due_date",
        "due_mileage",
        "maintenance_items",
        "is_completed",
        "created_at",
    )

    actions = None

    def has_add_permission(self, request: HttpRequest) -> bool:
        return False

    def has_change_permission(
        self, request: HttpRequest, obj: MaintenanceSchedule | None = None
    ) -> bool:
        return False

    def has_delete_permission(
        self, request: HttpRequest, obj: MaintenanceSchedule | None = None
    ) -> bool:
        return False

    @admin.display(description="Status")
    def schedule_status(self, obj: MaintenanceSchedule) -> str:
        """Return the current maintenance schedule status."""

        if obj.is_completed:
            return "Completed"

        if obj.is_overdue:
            return "Overdue"

        if obj.is_due:
            return "Due"

        if obj.is_reminder_due():
            return "Upcoming"

        return "Scheduled"
