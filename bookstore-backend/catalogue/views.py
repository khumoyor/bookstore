"""API view sets for authors, categories and books."""
from rest_framework import generics, viewsets
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import IsAuthenticatedOrReadOnly

from accounts.permissions import IsAdminOrReadOnly

from .filters import BookFilter
from .models import Author, Book, Category, Review
from .serializers import (
    AuthorSerializer,
    BookSerializer,
    CategorySerializer,
    ReviewSerializer,
)


class AuthorViewSet(viewsets.ModelViewSet):
    """CRUD for authors; writes restricted to administrators (FR-10)."""

    queryset = Author.objects.all()
    serializer_class = AuthorSerializer
    permission_classes = [IsAdminOrReadOnly]
    search_fields = ["name"]


class CategoryViewSet(viewsets.ModelViewSet):
    """CRUD for categories; writes restricted to administrators (FR-10)."""

    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAdminOrReadOnly]


class BookViewSet(viewsets.ModelViewSet):
    """Browse, search and filter books (FR-2, FR-3, FR-4)."""

    queryset = Book.objects.select_related("category").prefetch_related("authors")
    serializer_class = BookSerializer
    permission_classes = [IsAdminOrReadOnly]
    filterset_class = BookFilter
    search_fields = ["title", "isbn", "authors__name"]
    ordering_fields = ["price", "title", "created_at"]


class ReviewListCreateView(generics.ListCreateAPIView):
    """List reviews for a book, or add one (FR-4, FR-8).

    Creating a review requires authentication and proof that the user has
    purchased the book, enforcing the "purchased book" condition of FR-8.
    """

    serializer_class = ReviewSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    pagination_class = None

    def get_queryset(self):
        return Review.objects.filter(book_id=self.kwargs["book_id"])

    def perform_create(self, serializer):
        book_id = self.kwargs["book_id"]
        if not self._has_purchased(self.request.user, book_id):
            raise PermissionDenied("You can only review a book you have purchased.")
        serializer.save(user=self.request.user, book_id=book_id)

    @staticmethod
    def _has_purchased(user, book_id):
        """Return True if the user has an order containing the book."""
        from orders.models import OrderItem

        return OrderItem.objects.filter(
            order__user=user, book_id=book_id
        ).exists()
