"""Serializers for the catalogue module."""
from rest_framework import serializers

from .models import Author, Book, Category, Review


class AuthorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Author
        fields = ("id", "name", "bio")


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ("id", "name", "parent")


class BookSerializer(serializers.ModelSerializer):
    """Read/write serializer for books with nested author names."""

    author_names = serializers.SerializerMethodField()
    category_name = serializers.CharField(source="category.name", read_only=True)
    average_rating = serializers.SerializerMethodField()

    class Meta:
        model = Book
        fields = (
            "id",
            "title",
            "isbn",
            "description",
            "price",
            "stock",
            "in_stock",
            "published_year",
            "cover_image_url",
            "category",
            "category_name",
            "authors",
            "author_names",
            "average_rating",
            "created_at",
        )
        read_only_fields = ("id", "created_at", "in_stock")

    def get_author_names(self, obj):
        """Return the list of author names for display."""
        return [author.name for author in obj.authors.all()]

    def get_average_rating(self, obj):
        """Return the rounded average review rating, or None."""
        ratings = [review.rating for review in obj.reviews.all()]
        if not ratings:
            return None
        return round(sum(ratings) / len(ratings), 2)


class ReviewSerializer(serializers.ModelSerializer):
    """Serialize a book review (FR-4, FR-8)."""

    user_email = serializers.CharField(source="user.email", read_only=True)
    rating = serializers.IntegerField(min_value=1, max_value=5)

    class Meta:
        model = Review
        fields = ("id", "book", "user_email", "rating", "comment", "created_at")
        read_only_fields = ("id", "book", "user_email", "created_at")
