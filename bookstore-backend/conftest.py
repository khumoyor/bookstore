"""Shared fixtures for the test suite."""
import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from catalogue.models import Author, Book, Category

User = get_user_model()


@pytest.fixture
def api():
    """Return an unauthenticated API client."""
    return APIClient()


@pytest.fixture
def customer(db):
    """Return a registered customer."""
    return User.objects.create_user(email="c@example.com", password="pw-12345x")


@pytest.fixture
def admin(db):
    """Return an administrator user."""
    return User.objects.create_user(
        email="a@example.com", password="pw-12345x", role=User.Role.ADMIN
    )


@pytest.fixture
def auth(api):
    """Return a helper that authenticates the client as a given user."""

    def _auth(user):
        api.force_authenticate(user=user)
        return api

    return _auth


@pytest.fixture
def category(db):
    return Category.objects.create(name="Fiction")


@pytest.fixture
def book(db, category):
    author = Author.objects.create(name="Jane Doe")
    b = Book.objects.create(
        title="The Sea",
        isbn="1111111111111",
        description="A novel about the ocean and sailing.",
        price="20.00",
        stock=10,
        category=category,
    )
    b.authors.add(author)
    return b
