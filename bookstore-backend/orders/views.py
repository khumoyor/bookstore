"""API views for cart management, checkout and order history."""
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import IsAdminRole

from .models import Cart, CartItem, Order
from .serializers import (
    AddToCartSerializer,
    CartSerializer,
    OrderSerializer,
    OrderStatusSerializer,
)
from .services import CheckoutError, place_order


def _get_cart(user):
    """Return the user's cart, creating it on first access."""
    cart, _ = Cart.objects.get_or_create(user=user)
    return cart


class CartView(APIView):
    """Read the cart and add or remove items (FR-5)."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        cart = _get_cart(request.user)
        return Response(CartSerializer(cart).data)

    def post(self, request):
        serializer = AddToCartSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        cart = _get_cart(request.user)
        book = serializer.validated_data["book"]
        quantity = serializer.validated_data["quantity"]
        item, created = CartItem.objects.get_or_create(
            cart=cart, book=book, defaults={"quantity": quantity}
        )
        if not created:
            item.quantity += quantity
            item.save(update_fields=["quantity"])
        return Response(CartSerializer(cart).data, status=status.HTTP_201_CREATED)

    def delete(self, request):
        cart = _get_cart(request.user)
        book_id = request.data.get("book")
        CartItem.objects.filter(cart=cart, book_id=book_id).delete()
        return Response(CartSerializer(cart).data)


class CheckoutView(APIView):
    """Convert the cart into an order (FR-6)."""

    permission_classes = [IsAuthenticated]

    def post(self, request):
        cart = _get_cart(request.user)
        try:
            order = place_order(cart)
        except CheckoutError as exc:
            return Response(
                {"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST
            )
        return Response(
            OrderSerializer(order).data, status=status.HTTP_201_CREATED
        )


class OrderViewSet(viewsets.ReadOnlyModelViewSet):
    """List orders and let administrators advance order status (FR-7)."""

    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        if self.request.user.is_admin_role:
            return Order.objects.select_related("user").prefetch_related("items")
        return (
            Order.objects.filter(user=self.request.user)
            .select_related("user")
            .prefetch_related("items")
        )

    @action(
        detail=True,
        methods=["patch"],
        permission_classes=[IsAdminRole],
        url_path="status",
    )
    def update_status(self, request, pk=None):
        order = self.get_object()
        serializer = OrderStatusSerializer(
            order, data=request.data, partial=True
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(OrderSerializer(order).data)

    @action(detail=True, methods=["post"], url_path="pay")
    def pay(self, request, pk=None):
        """Mark a customer's own pending order as paid."""
        order = self.get_object()
        if order.user_id != request.user.id:
            raise PermissionDenied("You can only pay your own orders.")
        if order.status != Order.Status.PENDING:
            raise ValidationError(
                {"detail": "Only pending orders can be paid."}
            )
        order.status = Order.Status.PAID
        order.save(update_fields=["status"])
        return Response(OrderSerializer(order).data)
