"""API views for registration and the current user's profile."""
from rest_framework import generics, permissions

from .serializers import RegistrationSerializer, UserSerializer


class RegistrationView(generics.CreateAPIView):
    """Public endpoint that registers a new customer (FR-1)."""

    serializer_class = RegistrationSerializer
    permission_classes = [permissions.AllowAny]


class CurrentUserView(generics.RetrieveUpdateAPIView):
    """Return or update the authenticated user's own profile."""

    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user
