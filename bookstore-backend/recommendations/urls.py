"""Routes for the recommendations module."""
from django.urls import path

from .views import (
    BookAssistantView,
    PersonalShelfView,
    ProfileInsightView,
    ProfileRecommendationView,
    RecommendationView,
    SmartSearchView,
)

urlpatterns = [
    path("book/<int:book_id>/assistant/", BookAssistantView.as_view(), name="book-assistant"),
    path("book/<int:book_id>/", RecommendationView.as_view(), name="recommend-book"),
    path("profile/", ProfileRecommendationView.as_view(), name="recommend-profile"),
    path("profile/insights/", ProfileInsightView.as_view(), name="recommend-profile-insights"),
    path("search/", SmartSearchView.as_view(), name="smart-search"),
    path("shelves/", PersonalShelfView.as_view(), name="personal-shelves"),
]
