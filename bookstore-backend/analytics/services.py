"""Aggregation queries powering the administrator dashboard (FR-12)."""
from django.db.models import DecimalField, F, Sum
from django.db.models.functions import Coalesce, TruncDate

from catalogue.models import Book
from orders.models import Order, OrderItem


def revenue_summary():
    """Return total revenue and the number of paid/pending orders."""
    totals = Order.objects.aggregate(
        revenue=Coalesce(Sum("total"), 0, output_field=DecimalField()),
        orders=Coalesce(Sum(1), 0),
    )
    return {"total_revenue": totals["revenue"], "order_count": totals["orders"]}


def top_books(limit=5):
    """Return the best-selling books by quantity sold."""
    rows = (
        OrderItem.objects.values("book__title")
        .annotate(sold=Sum("quantity"))
        .order_by("-sold")[:limit]
    )
    return [{"title": r["book__title"], "sold": r["sold"]} for r in rows]


def revenue_by_day():
    """Return revenue grouped by calendar day."""
    rows = (
        Order.objects.annotate(day=TruncDate("created_at"))
        .values("day")
        .annotate(revenue=Sum("total"))
        .order_by("day")
    )
    return [{"day": r["day"], "revenue": r["revenue"]} for r in rows]


def low_stock(threshold=5):
    """Return books at or below a stock threshold."""
    rows = Book.objects.filter(stock__lte=threshold).values("title", "stock")
    return list(rows)
