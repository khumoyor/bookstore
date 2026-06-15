"""Tests for registration, authentication and roles."""
import pytest
from django.urls import reverse

pytestmark = pytest.mark.django_db


def test_registration_creates_customer(api):
    url = reverse("register")
    payload = {"email": "new@example.com", "password": "str0ng-pw-99", "full_name": "New"}
    response = api.post(url, payload)
    assert response.status_code == 201
    assert response.data["email"] == "new@example.com"


def test_registration_rejects_weak_password(api):
    url = reverse("register")
    response = api.post(url, {"email": "x@example.com", "password": "123"})
    assert response.status_code == 400


def test_me_requires_authentication(api):
    assert api.get(reverse("current-user")).status_code == 401


def test_me_returns_profile(auth, customer):
    client = auth(customer)
    response = client.get(reverse("current-user"))
    assert response.status_code == 200
    assert response.data["email"] == customer.email


def test_admin_role_flag(admin, customer):
    assert admin.is_admin_role is True
    assert customer.is_admin_role is False
