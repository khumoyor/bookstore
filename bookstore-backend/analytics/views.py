"""Administrator analytics dashboard endpoint (FR-12)."""
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import IsAdminRole

from .services import low_stock, revenue_by_day, revenue_summary, top_books


class DashboardView(APIView):
    """Return aggregated metrics for the admin dashboard."""

    permission_classes = [IsAdminRole]

    def get(self, request):
        data = revenue_summary()
        data["top_books"] = top_books()
        data["revenue_by_day"] = revenue_by_day()
        data["low_stock"] = low_stock()
        return Response(data)
