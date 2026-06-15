"""Tests for book reviews (FR-4, FR-8: only purchasers may review)."""
import pytest
from django.urls import reverse

from orders.models import Order, OrderItem

pytestmark = pytest.mark.django_db


def _purchase(user, book):
    order = Order.objects.create(user=user, total=book.price)
    OrderItem.objects.create(
        order=order, book=book, quantity=1, unit_price=book.price
    )


def test_anyone_can_list_reviews(api, book):
    url = reverse("book-reviews", args=[book.id])
    assert api.get(url).status_code == 200


def test_purchaser_can_review(auth, customer, book):
    _purchase(customer, book)
    client = auth(customer)
    url = reverse("book-reviews", args=[book.id])
    response = client.post(url, {"rating": 5, "comment": "Great read."})
    assert response.status_code == 201
    assert response.data["rating"] == 5


def test_non_purchaser_cannot_review(auth, customer, book):
    client = auth(customer)
    url = reverse("book-reviews", args=[book.id])
    response = client.post(url, {"rating": 4, "comment": "Nice."})
    assert response.status_code == 403


def test_rating_must_be_valid(auth, customer, book):
    _purchase(customer, book)
    client = auth(customer)
    url = reverse("book-reviews", args=[book.id])
    assert client.post(url, {"rating": 9}).status_code == 400
