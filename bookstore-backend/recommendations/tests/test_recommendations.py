"""Tests for the content-based recommender."""
import pytest
from django.urls import reverse

from catalogue.models import Author, Book, Category
from recommendations.services import (
    rank_for_query,
    rank_similar,
    recommend_for_book,
    recommend_for_profile,
    smart_search,
)

pytestmark = pytest.mark.django_db


def test_rank_similar_orders_by_content():
    docs = [
        "sailing ocean sea boat",
        "ocean sea waves water",
        "cooking recipes kitchen food",
    ]
    ranked = rank_similar(docs, target_index=0, top_n=2)
    assert ranked[0] == 1  # the other ocean book is most similar
    assert 2 in ranked


def test_rank_similar_handles_single_document():
    assert rank_similar(["only one"], 0) == []


def test_rank_for_query_prefers_matching_content():
    docs = [
        "fantasy magic dragon adventure",
        "startup business product metrics",
        "recipes kitchen cooking food",
    ]
    ranked = rank_for_query(docs, "fantasy adventure", top_n=2)
    assert ranked[0] == 0


def test_recommendation_endpoint(api, book):
    cat = book.category
    other = Book.objects.create(
        title="The Ocean", isbn="2222222222222",
        description="A story of the sea and sailing.", price="15.00",
        stock=4, category=cat,
    )
    other.authors.add(Author.objects.create(name="John Roe"))
    Book.objects.create(
        title="Cooking 101", isbn="3333333333333",
        description="Recipes for the kitchen.", price="9.00",
        stock=2, category=Category.objects.create(name="Cooking"),
    )
    response = api.get(reverse("recommend-book", args=[book.id]))
    assert response.status_code == 200
    titles = [b["title"] for b in response.data]
    assert "The Ocean" in titles


def test_profile_recommendation_endpoint(api):
    fantasy = Category.objects.create(name="Fantasy")
    business = Category.objects.create(name="Business")
    author = Author.objects.create(name="J.R.R. Tolkien")
    book = Book.objects.create(
        title="The Hobbit",
        isbn="4444444444444",
        description="A fantasy adventure with a dragon.",
        price="12.00",
        stock=4,
        category=fantasy,
    )
    book.authors.add(author)
    Book.objects.create(
        title="Business Metrics",
        isbn="5555555555555",
        description="Startup metrics and product growth.",
        price="20.00",
        stock=3,
        category=business,
    )
    response = api.get(
        reverse("recommend-profile"),
        {"genres": "Fantasy", "mood": "Adventure", "pace": "Immersive"},
    )
    assert response.status_code == 200
    assert response.data[0]["title"] == "The Hobbit"


def test_profile_insight_endpoint_includes_ai_metadata(api):
    fantasy = Category.objects.create(name="Fantasy")
    author = Author.objects.create(name="J.R.R. Tolkien")
    book = Book.objects.create(
        title="The Hobbit",
        isbn="1212121212121",
        description="A fantasy adventure with a dragon.",
        price="12.00",
        stock=4,
        category=fantasy,
    )
    book.authors.add(author)
    response = api.get(
        reverse("recommend-profile-insights"),
        {"genres": "Fantasy", "mood": "Adventure", "pace": "Immersive"},
    )
    assert response.status_code == 200
    assert response.data[0]["book"]["title"] == "The Hobbit"
    assert response.data[0]["match_score"] >= 60
    assert "Recommended because" in response.data[0]["why"]


def test_smart_search_prefers_semantic_match():
    fantasy = Category.objects.create(name="Fantasy")
    business = Category.objects.create(name="Business")
    author = Author.objects.create(name="J.R.R. Tolkien")
    hobbit = Book.objects.create(
        title="The Hobbit",
        isbn="1313131313131",
        description="A fantasy adventure with a dragon.",
        price="12.00",
        stock=4,
        category=fantasy,
    )
    hobbit.authors.add(author)
    Book.objects.create(
        title="Business Metrics",
        isbn="1414141414141",
        description="Startup metrics and product growth.",
        price="20.00",
        stock=3,
        category=business,
    )

    results = smart_search(
        "dragon adventure",
        Book.objects.prefetch_related("authors").select_related("category"),
        top_n=2,
    )

    assert results[0]["book"].title == "The Hobbit"
    assert results[0]["match_score"] >= 60


def test_smart_search_endpoint(api):
    category = Category.objects.create(name="Science Fiction")
    Book.objects.create(
        title="Dune",
        isbn="1515151515151",
        description="Desert politics, prophecy and science fiction empires.",
        price="22.00",
        stock=4,
        category=category,
    )
    response = api.get(reverse("smart-search"), {"q": "desert empire politics"})
    assert response.status_code == 200
    assert response.data[0]["book"]["title"] == "Dune"


def test_personal_shelves_endpoint(api):
    category = Category.objects.create(name="Fantasy")
    author = Author.objects.create(name="Fantasy Author")
    for index in range(1, 6):
        book = Book.objects.create(
            title=f"Fantasy Book {index}",
            isbn=f"161616161616{index}",
            description="Fantasy adventure magic quest.",
            price="10.00",
            stock=4,
            category=category,
        )
        book.authors.add(author)

    response = api.get(
        reverse("personal-shelves"),
        {"genres": "Fantasy", "mood": "Adventure", "pace": "Immersive"},
    )

    assert response.status_code == 200
    assert response.data[0]["label"] == "For you"
    assert response.data[0]["items"][0]["book"]["title"].startswith("Fantasy Book")


def test_book_assistant_endpoint(api):
    category = Category.objects.create(name="Classics")
    book = Book.objects.create(
        title="Pride and Prejudice",
        isbn="1717171717171",
        description="A classic social comedy about manners and marriage.",
        price="12.50",
        stock=4,
        category=category,
    )
    response = api.get(reverse("book-assistant", args=[book.id]))
    assert response.status_code == 200
    assert "summary" in response.data
    assert "Classics" in response.data["best_for"][0]


def test_profile_recommendations_skip_generated_duplicate_titles():
    fantasy = Category.objects.create(name="Fantasy")
    author = Author.objects.create(name="J.R.R. Tolkien")
    first = Book.objects.create(
        title="The Hobbit",
        isbn="6666666666666",
        description="A fantasy adventure with a dragon.",
        price="12.00",
        stock=4,
        category=fantasy,
    )
    first.authors.add(author)
    duplicate = Book.objects.create(
        title="0001 - The Hobbit",
        isbn="7777777777777",
        description="A fantasy adventure with a dragon.",
        price="12.00",
        stock=4,
        category=fantasy,
    )
    duplicate.authors.add(author)
    second = Book.objects.create(
        title="A Game of Thrones",
        isbn="8888888888888",
        description="Epic fantasy politics and adventure.",
        price="20.00",
        stock=5,
        category=fantasy,
    )
    second.authors.add(Author.objects.create(name="George R.R. Martin"))

    results = recommend_for_profile(
        {"genres": ["Fantasy"], "pace": "Immersive", "mood": "Adventure"},
        Book.objects.prefetch_related("authors").select_related("category"),
        top_n=3,
    )

    normalised_titles = [book.title.replace("0001 - ", "") for book in results]
    assert normalised_titles.count("The Hobbit") == 1


def test_book_recommendations_skip_same_generated_title():
    fantasy = Category.objects.create(name="Fantasy")
    author = Author.objects.create(name="J.R.R. Tolkien")
    target = Book.objects.create(
        title="The Hobbit",
        isbn="1818181818181",
        description="A fantasy adventure with a dragon.",
        price="12.00",
        stock=4,
        category=fantasy,
    )
    target.authors.add(author)
    duplicate = Book.objects.create(
        title="0001 - The Hobbit",
        isbn="1919191919191",
        description="A fantasy adventure with a dragon.",
        price="12.00",
        stock=4,
        category=fantasy,
    )
    duplicate.authors.add(author)
    other = Book.objects.create(
        title="A Game of Thrones",
        isbn="2020202020202",
        description="Epic fantasy politics and adventure.",
        price="20.00",
        stock=5,
        category=fantasy,
    )

    results = recommend_for_book(
        target,
        Book.objects.exclude(pk=target.pk).prefetch_related("authors").select_related("category"),
        top_n=3,
    )

    assert duplicate not in results
    assert other in results
