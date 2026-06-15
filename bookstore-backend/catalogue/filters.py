"""Filter set for the book catalogue (FR-3)."""
from django_filters import rest_framework as filters

from .models import Book


class BookFilter(filters.FilterSet):
    """Filter books by category, availability and price range."""

    min_price = filters.NumberFilter(field_name="price", lookup_expr="gte")
    max_price = filters.NumberFilter(field_name="price", lookup_expr="lte")
    in_stock = filters.BooleanFilter(method="filter_in_stock")

    class Meta:
        model = Book
        fields = ["category", "min_price", "max_price", "in_stock"]

    def filter_in_stock(self, queryset, name, value):
        """Restrict to books that are (not) in stock."""
        if value:
            return queryset.filter(stock__gt=0)
        return queryset.filter(stock=0)
