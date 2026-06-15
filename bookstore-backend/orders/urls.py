"""Routes for the orders module."""
from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import CartView, CheckoutView, OrderViewSet

router = DefaultRouter()
router.register("orders", OrderViewSet, basename="order")

urlpatterns = [
    path("cart/", CartView.as_view(), name="cart"),
    path("checkout/", CheckoutView.as_view(), name="checkout"),
] + router.urls
