"""Tests for cart management and the checkout transaction."""
import pytest
from django.urls import reverse

from catalogue.models import Book
from orders.models import Cart, Order
from orders.services import CheckoutError, place_order

pytestmark = pytest.mark.django_db


def _add(client, book, qty=1):
    return client.post(reverse("cart"), {"book": book.id, "quantity": qty})


def test_add_to_cart(auth, customer, book):
    client = auth(customer)
    response = _add(client, book, 2)
    assert response.status_code == 201
    assert response.data["items"][0]["quantity"] == 2


def test_checkout_creates_order_and_reduces_stock(auth, customer, book):
    client = auth(customer)
    _add(client, book, 3)
    response = client.post(reverse("checkout"))
    assert response.status_code == 201
    assert response.data["total"] == "60.00"
    book.refresh_from_db()
    assert book.stock == 7
    assert Order.objects.filter(user=customer).count() == 1


def test_checkout_empty_cart_fails(auth, customer):
    client = auth(customer)
    assert client.post(reverse("checkout")).status_code == 400


def test_place_order_rejects_insufficient_stock(customer, book):
    cart = Cart.objects.create(user=customer)
    cart.items.create(book=book, quantity=999)
    with pytest.raises(CheckoutError):
        place_order(cart)
    book.refresh_from_db()
    assert book.stock == 10  # unchanged because the transaction rolled back


def test_order_history_is_scoped_to_user(auth, customer, book):
    client = auth(customer)
    _add(client, book, 1)
    client.post(reverse("checkout"))
    response = client.get(reverse("order-list"))
    assert response.data["count"] == 1


def test_customer_can_pay_pending_order(auth, customer, book):
    client = auth(customer)
    _add(client, book, 1)
    checkout = client.post(reverse("checkout"))
    order_id = checkout.data["id"]
    response = client.post(reverse("order-pay", args=[order_id]))
    assert response.status_code == 200
    assert response.data["status"] == Order.Status.PAID
    assert Order.objects.get(id=order_id).status == Order.Status.PAID
