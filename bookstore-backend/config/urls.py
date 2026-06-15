"""Root URL configuration for the bookstore information system."""
from django.contrib import admin
from django.urls import include, path
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/auth/token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("api/auth/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("api/accounts/", include("accounts.urls")),
    path("api/catalogue/", include("catalogue.urls")),
    path("api/orders/", include("orders.urls")),
    path("api/recommendations/", include("recommendations.urls")),
    path("api/analytics/", include("analytics.urls")),
]
