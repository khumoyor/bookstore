"""Routes for the catalogue module."""
from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import AuthorViewSet, BookViewSet, CategoryViewSet, ReviewListCreateView

router = DefaultRouter()
router.register("authors", AuthorViewSet)
router.register("categories", CategoryViewSet)
router.register("books", BookViewSet)

urlpatterns = router.urls + [
    path("books/<int:book_id>/reviews/", ReviewListCreateView.as_view(),
         name="book-reviews"),
]
