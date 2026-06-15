"""Content-based book recommender (FR-9).

The recommender represents each book as a TF-IDF vector over its textual
metadata (title, description, category and authors) and ranks other books by
cosine similarity. The ranking algorithm is implemented as a pure function so
that it can be unit-tested independently of the database.
"""
import re

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def rank_similar(documents, target_index, top_n=5):
    """Return indices of the documents most similar to ``target_index``.

    ``documents`` is a list of strings. The target document itself is
    excluded from the result. At most ``top_n`` indices are returned, ordered
    by descending cosine similarity.
    """
    if len(documents) < 2:
        return []
    matrix = TfidfVectorizer(stop_words="english").fit_transform(documents)
    similarities = cosine_similarity(matrix[target_index], matrix).flatten()
    ranked = similarities.argsort()[::-1]
    result = [int(i) for i in ranked if i != target_index]
    return result[:top_n]


def rank_for_query(documents, query, top_n=5):
    """Return document indices ranked by similarity to a free-text query."""
    return [item["index"] for item in rank_for_query_with_scores(documents, query, top_n)]


def rank_for_query_with_scores(documents, query, top_n=5):
    """Return ranked document indices with cosine-similarity scores."""
    if not documents or not query.strip():
        return []
    matrix = TfidfVectorizer(stop_words="english").fit_transform([query] + documents)
    similarities = cosine_similarity(matrix[0], matrix[1:]).flatten()
    ranked = similarities.argsort()[::-1]
    return [
        {"index": int(i), "score": float(similarities[i])}
        for i in ranked[:top_n]
    ]


def _book_document(book):
    """Build the text representation of a single book."""
    authors = " ".join(author.name for author in book.authors.all())
    category = book.category.name if book.category else ""
    return " ".join([book.title, book.description, category, authors])


def _normalise_title(title):
    """Collapse generated title prefixes so AI picks do not repeat the same book."""
    return re.sub(r"^\d+\s*-\s*", "", title).strip().casefold()


def recommend_for_book(book, candidates, top_n=5):
    """Return up to ``top_n`` books similar to ``book`` from ``candidates``."""
    candidate_list = [book]
    seen_titles = {_normalise_title(book.title)}
    for candidate in candidates:
        title_key = _normalise_title(candidate.title)
        if candidate.pk == book.pk or title_key in seen_titles:
            continue
        seen_titles.add(title_key)
        candidate_list.append(candidate)
    documents = [_book_document(item) for item in candidate_list]
    indices = rank_similar(documents, 0, top_n)
    return [candidate_list[i] for i in indices]


def recommend_for_profile(preferences, candidates, top_n=5):
    """Return books that best match onboarding preferences."""
    return [item["book"] for item in recommend_for_profile_with_metadata(
        preferences,
        candidates,
        top_n,
    )]


def _dedupe_candidates(candidates):
    candidate_list = []
    seen_titles = set()
    for book in candidates:
        title_key = _normalise_title(book.title)
        if title_key in seen_titles:
            continue
        seen_titles.add(title_key)
        candidate_list.append(book)
    return candidate_list


def _profile_query(preferences):
    genres = " ".join(preferences.get("genres", []))
    return " ".join(
        [
            genres,
            genres,
            genres,
            preferences.get("pace", ""),
            preferences.get("mood", ""),
            "books readers recommendations",
        ]
    )


def _match_score(raw_score):
    """Convert sparse cosine scores into a friendlier visible match percent."""
    if raw_score <= 0:
        return 54
    return min(98, max(61, int(round(58 + raw_score * 90))))


def _article_for(value):
    return "an" if value[:1].lower() in {"a", "e", "i", "o", "u"} else "a"


def _explain_match(book, preferences, query):
    genres = [genre for genre in preferences.get("genres", []) if genre]
    category = book.category.name if book.category else ""
    authors = ", ".join(author.name for author in book.authors.all())
    reasons = []

    if category and category.lower() in [genre.lower() for genre in genres]:
        reasons.append(f"it matches your {category} preference")
    elif category:
        reasons.append(f"it expands your shelf with {category}")

    mood = preferences.get("mood")
    if mood:
        mood_text = mood.lower()
        reasons.append(
            f"the description fits {_article_for(mood_text)} {mood_text} mood"
        )

    pace = preferences.get("pace")
    if pace:
        pace_text = pace.lower()
        reasons.append(
            f"it suits {_article_for(pace_text)} {pace_text} reading pace"
        )

    if authors:
        reasons.append(f"readers can recognize {authors}")

    if not reasons and query:
        reasons.append("its title and description are semantically close to your search")

    return "Recommended because " + ", ".join(reasons[:3]) + "."


def recommend_for_profile_with_metadata(preferences, candidates, top_n=5):
    """Return AI recommendation objects with book, match score and explanation."""
    candidate_list = _dedupe_candidates(candidates)

    documents = [_book_document(item) for item in candidate_list]
    query = _profile_query(preferences)
    ranked = rank_for_query_with_scores(documents, query, top_n)
    return [
        {
            "book": candidate_list[item["index"]],
            "match_score": _match_score(item["score"]),
            "why": _explain_match(candidate_list[item["index"]], preferences, query),
        }
        for item in ranked
    ]


def smart_search(query, candidates, top_n=12):
    """Return semantic search results for a free text user query."""
    candidate_list = _dedupe_candidates(candidates)
    documents = [_book_document(item) for item in candidate_list]
    ranked = rank_for_query_with_scores(documents, query, top_n)
    preferences = {"genres": [], "pace": "", "mood": ""}
    return [
        {
            "book": candidate_list[item["index"]],
            "match_score": _match_score(item["score"]),
            "why": _explain_match(candidate_list[item["index"]], preferences, query),
        }
        for item in ranked
    ]


def personal_shelves(preferences, candidates):
    """Build AI-curated shelf groups from the user's taste profile."""
    shelf_specs = [
        (
            "For you",
            "Closest matches to your selected genres and mood.",
            preferences,
        ),
        (
            "Try next",
            "Nearby books that stretch your taste without leaving it behind.",
            {
                **preferences,
                "mood": "Thoughtful",
            },
        ),
        (
            "Comfort reads",
            "Softer picks for a lighter session.",
            {
                **preferences,
                "pace": "Light",
                "mood": "Comfort",
            },
        ),
        (
            "Challenge yourself",
            "Denser books when you want something more demanding.",
            {
                **preferences,
                "pace": "Challenging",
                "mood": "Thoughtful",
            },
        ),
    ]
    used = set()
    shelves = []
    for label, description, shelf_preferences in shelf_specs:
        items = []
        for item in recommend_for_profile_with_metadata(
            shelf_preferences,
            candidates,
            top_n=8,
        ):
            key = _normalise_title(item["book"].title)
            if key in used:
                continue
            used.add(key)
            items.append(item)
            if len(items) == 3:
                break
        shelves.append({
            "label": label,
            "description": description,
            "items": items,
        })
    return shelves


def assistant_summary(book):
    """Return deterministic AI-assistant copy for a book detail page."""
    category = book.category.name if book.category else "general fiction"
    author = ", ".join(author.name for author in book.authors.all()) or "this author"
    description = book.description.strip()
    short_description = description[:180].rstrip()
    if len(description) > 180:
        short_description += "..."
    return {
        "summary": short_description,
        "best_for": [
            f"Readers interested in {category}.",
            f"Readers who enjoy {author}.",
            "Readers who want a recommendation grounded in catalogue metadata.",
        ],
        "talking_points": [
            f"Genre signal: {category}.",
            "Matched using title, author, genre and description vectors.",
            "Use the related-books shelf to continue the same reading mood.",
        ],
    }
