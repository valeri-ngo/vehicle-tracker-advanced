from decimal import Decimal

from django import template

register = template.Library()


@register.filter
def format_mileage(value: int | None) -> str:
    """Format mileage with thousands separators and a kilometer suffix."""

    if value is None:
        return "—"

    return f"{value:,}".replace(",", " ") + " km"


@register.filter
def format_currency(value: Decimal | None) -> str:
    """Format monetary values with thousands separators and a euro suffix."""

    if value is None:
        return "—"

    return f"{value:,.2f}".replace(",", " ") + " €"
