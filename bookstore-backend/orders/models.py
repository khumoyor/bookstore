"""Order-processing domain models: carts and orders."""
from django.conf import settings
from django.db import models

from catalogue.models import Book


class Cart(models.Model):
    """A single shopping cart belonging to one user."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="cart"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Cart({self.user.email})"

    @property
    def total(self):
        """Return the total monetary value of the cart."""
        return sum(item.subtotal for item in self.items.all())


class CartItem(models.Model):
    """A book and quantity within a cart."""

    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name="items")
    book = models.ForeignKey(Book, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    class Meta:
        unique_together = ("cart", "book")

    @property
    def subtotal(self):
        """Return the price of this line item."""
        return self.book.price * self.quantity


class Order(models.Model):
    """A confirmed order placed by a customer."""

    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        PAID = "PAID", "Paid"
        SHIPPED = "SHIPPED", "Shipped"
        CANCELLED = "CANCELLED", "Cancelled"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="orders"
    )
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.PENDING
    )
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Order #{self.pk} ({self.user.email})"


class OrderItem(models.Model):
    """A line item within an order, capturing the price at purchase time."""

    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    book = models.ForeignKey(Book, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField()
    unit_price = models.DecimalField(max_digits=8, decimal_places=2)

    @property
    def subtotal(self):
        """Return the price of this order line."""
        return self.unit_price * self.quantity
