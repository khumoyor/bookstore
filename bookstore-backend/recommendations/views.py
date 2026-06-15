"""API view that returns content-based recommendations for a book."""
from rest_framework.generics import get_object_or_404
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from catalogue.models import Book
from catalogue.serializers import BookSerializer

from .services import (
    assistant_summary,
    personal_shelves,
    recommend_for_book,
    recommend_for_profile,
    recommend_for_profile_with_metadata,
    smart_search,
)


class RecommendationView(APIView):
    """Return books similar to a given book (FR-9)."""

    permission_classes = [AllowAny]

    def get(self, request, book_id):
        book = get_object_or_404(Book, pk=book_id)
        candidates = (
            Book.objects.exclude(pk=book.pk)
            .prefetch_related("authors")
            .select_related("category")
        )
        recommended = recommend_for_book(book, candidates, top_n=5)
        return Response(BookSerializer(recommended, many=True).data)


class ProfileRecommendationView(APIView):
    """Return AI-style picks based on onboarding reading preferences."""

    permission_classes = [AllowAny]

    def get(self, request):
        genres = request.query_params.get("genres", "")
        preferences = {
            "genres": [item.strip() for item in genres.split(",") if item.strip()],
            "pace": request.query_params.get("pace", ""),
            "mood": request.query_params.get("mood", ""),
        }
        candidates = Book.objects.prefetch_related("authors").select_related("category")
        recommended = recommend_for_profile(preferences, candidates, top_n=4)
        return Response(BookSerializer(recommended, many=True).data)


def _preferences_from_request(request):
    genres = request.query_params.get("genres", "")
    return {
        "genres": [item.strip() for item in genres.split(",") if item.strip()],
        "pace": request.query_params.get("pace", ""),
        "mood": request.query_params.get("mood", ""),
    }


def _candidate_books():
    return Book.objects.prefetch_related("authors").select_related("category")


def _recommendation_payload(items):
    payload = []
    for item in items:
        data = BookSerializer(item["book"]).data
        payload.append({
            "book": data,
            "match_score": item["match_score"],
            "why": item["why"],
        })
    return payload


class ProfileInsightView(APIView):
    """Return profile recommendations with visible AI metadata."""

    permission_classes = [AllowAny]

    def get(self, request):
        items = recommend_for_profile_with_metadata(
            _preferences_from_request(request),
            _candidate_books(),
            top_n=4,
        )
        return Response(_recommendation_payload(items))


class SmartSearchView(APIView):
    """Return semantic search results ranked by catalogue metadata."""

    permission_classes = [AllowAny]

    def get(self, request):
        query = request.query_params.get("q", "")
        if not query.strip():
            return Response([])
        items = smart_search(query, _candidate_books(), top_n=12)
        return Response(_recommendation_payload(items))


class PersonalShelfView(APIView):
    """Return AI-curated shelf groups for the user's taste profile."""

    permission_classes = [AllowAny]

    def get(self, request):
        shelves = personal_shelves(_preferences_from_request(request), _candidate_books())
        return Response([
            {
                "label": shelf["label"],
                "description": shelf["description"],
                "items": _recommendation_payload(shelf["items"]),
            }
            for shelf in shelves
        ])


class BookAssistantView(APIView):
    """Return assistant copy for a book detail page."""

    permission_classes = [AllowAny]

    def get(self, request, book_id):
        book = get_object_or_404(_candidate_books(), pk=book_id)
        return Response(assistant_summary(book))
