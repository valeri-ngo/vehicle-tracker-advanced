from django import template

from accounts.models import Account
from common.quotas import get_subscription_plan
from maintenance.models import MaintenanceSchedule

register = template.Library()


@register.inclusion_tag("components/maintenance_status.html")
def maintenance_status(schedule: MaintenanceSchedule) -> dict[str, str]:
    """Provide the display context for a maintenance schedule status."""

    status: str

    if schedule.is_completed:
        status = "completed"

    elif schedule.is_overdue:
        status = "overdue"

    elif schedule.is_due:
        status = "due"

    elif schedule.is_reminder_due():
        status = "upcoming"

    else:
        status = "scheduled"

    return {
        "status": status,
        "label": status.capitalize(),
    }


@register.inclusion_tag("components/subscription_badge.html")
def subscription_badge(user: Account) -> dict[str, str]:
    """Provide the display context for a user's subscription badge."""

    plan: str = get_subscription_plan(user)

    return {"plan": plan.lower(), "label": plan}
