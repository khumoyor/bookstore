"""Tests for catalogue browsing, search, filtering and access control."""
import pytest
from django.urls import reverse

pytestmark = pytest.mark.django_db


def test_anonymous_can_list_books(api, book):
    response = api.get(reverse("book-list"))
    assert response.status_code == 200
    assert response.data["count"] == 1


def test_search_by_title(api, book):
    response = api.get(reverse("book-list"), {"search": "Sea"})
    assert response.data["count"] == 1
    assert api.get(reverse("book-list"), {"search": "zzz"}).data["count"] == 0


def test_filter_by_price(api, book):
    assert api.get(reverse("book-list"), {"max_price": "10"}).data["count"] == 0
    assert api.get(reverse("book-list"), {"min_price": "10"}).data["count"] == 1


def test_customer_cannot_create_book(auth, customer, category):
    client = auth(customer)
    payload = {"title": "X", "isbn": "9999999999999", "price": "5.00", "category": category.id}
    assert client.post(reverse("book-list"), payload).status_code == 403


def test_admin_can_create_book(auth, admin, category):
    client = auth(admin)
    payload = {"title": "X", "isbn": "9999999999999", "price": "5.00", "category": category.id}
    assert client.post(reverse("book-list"), payload).status_code == 201


def test_review_requires_purchase(auth, customer, book):
    client = auth(customer)
    url = reverse("book-reviews", args=[book.id])
    # Without a prior purchase the review is forbidden.
    response = client.post(url, {"book": book.id, "rating": 5, "comment": "Great."})
    assert response.status_code == 403


def test_review_visible_after_purchase(auth, customer, book):
    client = auth(customer)
    client.post(reverse("cart"), {"book": book.id, "quantity": 1})
    client.post(reverse("checkout"))
    url = reverse("book-reviews", args=[book.id])
    create = client.post(url, {"book": book.id, "rating": 4, "comment": "Solid."})
    assert create.status_code == 201
    listing = client.get(url)
    assert len(listing.data) == 1
    assert listing.data[0]["rating"] == 4
