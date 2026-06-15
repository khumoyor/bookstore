"""Tests for the administrator analytics dashboard."""
import pytest
from django.urls import reverse

pytestmark = pytest.mark.django_db


def test_dashboard_forbidden_for_customer(auth, customer):
    assert auth(customer).get(reverse("dashboard")).status_code == 403


def test_dashboard_accessible_to_admin(auth, admin):
    response = auth(admin).get(reverse("dashboard"))
    assert response.status_code == 200
    assert "total_revenue" in response.data
    assert "top_books" in response.data
