from django.contrib import admin
from django.contrib.auth.admin import GroupAdmin as BaseGroupAdmin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import Group
from django.db.models import Exists, OuterRef, QuerySet
from django.forms import ModelForm
from django.forms.models import BaseInlineFormSet
from django.http import HttpRequest
from unfold.admin import ModelAdmin

from common.mixins import SuperuserOnlyAdminMixin
from common.quotas import get_subscription_plan

from .models import Account


@admin.register(Account)
class AccountAdmin(
    SuperuserOnlyAdminMixin,
    UserAdmin,
    ModelAdmin,
):
    """Configure the administrative interface for user accounts."""

    list_display = (
        "username",
        "email",
        "phone_number",
        "subscription_plan",
        "is_active",
        "is_staff",
        "is_superuser",
        "date_joined",
    )

    list_filter = (
        "is_active",
        "is_staff",
        "is_superuser",
        "groups",
    )

    search_fields = (
        "username",
        "email",
        "first_name",
        "last_name",
        "phone_number",
    )

    ordering = ("-date_joined",)

    readonly_fields = (
        "last_login",
        "date_joined",
    )

    fieldsets = (
        (
            "Credentials",
            {
                "fields": (
                    "username",
                    "password",
                )
            },
        ),
        (
            "Personal Information",
            {
                "fields": (
                    "first_name",
                    "last_name",
                    "email",
                    "phone_number",
                ),
            },
        ),
        (
            "Permissions",
            {
                "fields": (
                    "is_active",
                    "is_staff",
                    "is_superuser",
                    "groups",
                    "user_permissions",
                ),
            },
        ),
        (
            "Important Dates",
            {
                "fields": (
                    "last_login",
                    "date_joined",
                ),
            },
        ),
    )

    add_fieldsets = (
        (
            "Credentials",
            {
                "classes": ("wide",),
                "fields": (
                    "username",
                    "usable_password",
                    "password1",
                    "password2",
                ),
            },
        ),
        (
            "Personal Information",
            {
                "fields": (
                    "first_name",
                    "last_name",
                    "email",
                    "phone_number",
                ),
            },
        ),
    )

    @admin.display(description="Subscription")
    def subscription_plan(self, obj: Account) -> str:
        """Return the user's current subscription plan."""

        return get_subscription_plan(obj)

    def get_queryset(self, request: HttpRequest) -> QuerySet[Account]:
        """Return accounts with annotated VIP subscription membership."""

        queryset = super().get_queryset(request)

        vip_membership = Account.groups.through.objects.filter(
            account_id=OuterRef("pk"),
            group__name="VIP",
        )

        has_vip_subscription = queryset.annotate(
            has_vip_subscription=Exists(vip_membership)
        )

        return has_vip_subscription

    def save_model(
        self, request: HttpRequest, obj: Account, form: ModelForm, change: bool
    ) -> None:
        """Save an account created or modified through the admin interface."""

        super().save_model(request=request, obj=obj, form=form, change=change)

    def save_related(
        self,
        request: HttpRequest,
        form: ModelForm,
        formsets: list[BaseInlineFormSet],
        change: bool,
    ) -> None:
        """Assign the default subscription group to newly created accounts."""

        super().save_related(request, form, formsets, change)

        if change:
            return

        account: Account = form.instance

        free_group: Group = Group.objects.get(name="Free")

        account.groups.add(free_group)


@admin.register(Group)
class GroupAdmin(
    SuperuserOnlyAdminMixin,
    BaseGroupAdmin,
    ModelAdmin,
):
    """Configure secure administration of permission groups."""

    admin.site.unregister(Group)
