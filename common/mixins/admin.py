from django.db.models import Model
from django.http import HttpRequest


class SuperuserOnlyAdminMixin:
    """Restrict administrative model access to superusers."""

    def has_module_permission(self, request: HttpRequest) -> bool:
        """Restrict account module access to superusers."""

        has_permission = super().has_module_permission(request)

        return bool(request.user.is_superuser) and has_permission

    def has_view_permission(
        self, request: HttpRequest, obj: Model | None = None
    ) -> bool:
        """Restrict account viewing to superusers."""

        has_view_permission = super().has_view_permission(request, obj)

        return bool(request.user.is_superuser) and has_view_permission

    def has_add_permission(self, request: HttpRequest) -> bool:
        """Restrict account creation to superusers."""

        has_add_permission = super().has_add_permission(request)

        return bool(request.user.is_superuser) and has_add_permission

    def has_change_permission(
        self, request: HttpRequest, obj: Model | None = None
    ) -> bool:
        """Restrict account modification to superusers."""

        has_change_permission = super().has_change_permission(request, obj)

        return bool(request.user.is_superuser) and has_change_permission

    def has_delete_permission(
        self, request: HttpRequest, obj: Model | None = None
    ) -> bool:
        """Restrict account deletion to superusers."""

        has_delete_permission = super().has_delete_permission(request, obj)

        return bool(request.user.is_superuser) and has_delete_permission


class ReadOnlyAdminMixin:
    """Prevent adding, modifying, and deleting objects through the admin."""

    def has_add_permission(self, request: HttpRequest) -> bool:
        return False

    def has_change_permission(
        self, request: HttpRequest, obj: Model | None = None
    ) -> bool:
        return False

    def has_delete_permission(
        self, request: HttpRequest, obj: Model | None = None
    ) -> bool:
        return False
