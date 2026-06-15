"""Order-processing services kept separate from the API layer.

Isolating the checkout logic in a single transactional function keeps the
view thin and the business rule (stock validation, atomic order creation)
easy to test and to measure.
"""
from django.db import transaction

from .models import Order, OrderItem


class CheckoutError(Exception):
    """Raised when an order cannot be placed."""


def _validate_stock(items):
    """Raise CheckoutError if any item exceeds available stock."""
    for item in items:
        if item.quantity > item.book.stock:
            raise CheckoutError(f"Insufficient stock for '{item.book.title}'.")


@transaction.atomic
def place_order(cart):
    """Create an order from a cart atomically and clear the cart (FR-6).

    The whole operation runs in a single transaction so that an order is
    either fully recorded with stock adjusted, or not at all (NFR-3).
    """
    items = list(cart.items.select_related("book"))
    if not items:
        raise CheckoutError("The cart is empty.")
    _validate_stock(items)

    order = Order.objects.create(user=cart.user, total=0)
    total = 0
    for item in items:
        OrderItem.objects.create(
            order=order,
            book=item.book,
            quantity=item.quantity,
            unit_price=item.book.price,
        )
        item.book.stock -= item.quantity
        item.book.save(update_fields=["stock"])
        total += item.book.price * item.quantity

    order.total = total
    order.save(update_fields=["total"])
    cart.items.all().delete()
    return order
