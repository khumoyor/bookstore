import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import {
  fetchBooks,
  fetchPersonalShelves,
  fetchProfileInsights,
  fetchSmartSearch,
} from "../api/client";
import type { AIRecommendation, Book, PersonalShelf } from "../api/types";
import BookCard from "../components/BookCard";
import { readPreferences } from "./OnboardingPage";

const PAGE_SIZE = 12;

export default function CatalogPage() {
  const [books, setBooks] = useState<Book[]>([]);
  const [count, setCount] = useState(0);
  const [search, setSearch] = useState("");
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(true);
  const [suggestions, setSuggestions] = useState<AIRecommendation[]>([]);
  const [semanticResults, setSemanticResults] = useState<AIRecommendation[]>([]);
  const [shelves, setShelves] = useState<PersonalShelf[]>([]);
  const [suggestionLabel, setSuggestionLabel] = useState("");
  const totalPages = Math.max(1, Math.ceil(count / PAGE_SIZE));
  const activeProfile = suggestionLabel || "your reading taste";
  const usingSmartSearch = search.trim().length > 0;

  useEffect(() => {
    let active = true;
    setLoading(true);
    if (usingSmartSearch) {
      fetchSmartSearch(search)
        .then((items) => {
          if (active) {
            setSemanticResults(items);
            setBooks(items.map((item) => item.book));
            setCount(items.length);
          }
        })
        .finally(() => {
          if (active) {
            setLoading(false);
          }
        });
      return () => {
        active = false;
      };
    }

    setSemanticResults([]);
    fetchBooks({ page })
      .then((page) => {
        if (active) {
          setBooks(page.results);
          setCount(page.count);
        }
      })
      .finally(() => {
        if (active) {
          setLoading(false);
        }
      });
    return () => {
      active = false;
    };
  }, [search, page, usingSmartSearch]);

  useEffect(() => {
    let active = true;
    const preferences = readPreferences();
    if (!preferences?.genres.length) {
      return undefined;
    }

    setSuggestionLabel(preferences.genres.join(", "));
    fetchProfileInsights(preferences).then((items) => {
      if (active) {
        setSuggestions(items);
      }
    });
    fetchPersonalShelves(preferences).then((items) => {
      if (active) {
        setShelves(items);
      }
    });

    return () => {
      active = false;
    };
  }, []);

  return (
    <div className="catalog-shell">
      <section className="catalog-hero">
        <div>
          <span className="eyebrow">AI bookstore</span>
          <h1>Find a book that fits tonight.</h1>
          <p>
            Browse real titles, tune your taste profile, and let the recommender
            surface books from the catalogue.
          </p>
        </div>
        <div className="catalog-hero-panel" aria-label="Catalogue stats">
          <span>{count || "1k+"}</span>
          <p>books indexed for discovery</p>
        </div>
      </section>

      <div className="container catalog-container">
      {suggestions.length > 0 && (
        <section className="suggestions ai-panel">
          <div className="section-heading">
            <div>
              <span className="eyebrow">AI picks</span>
              <h2>Suggested for you</h2>
              <p>
                Ranked from title, author, genre and description similarity
                based on {activeProfile.toLowerCase()}.
              </p>
            </div>
            <Link to="/onboarding">Change preferences</Link>
          </div>
          <div className="book-grid suggestion-grid">
            {suggestions.map((item) => (
              <BookCard
                key={item.book.id}
                book={item.book}
                matchScore={item.match_score}
                why={item.why}
              />
            ))}
          </div>
        </section>
      )}
      {suggestions.length === 0 && (
        <section className="preference-callout ai-empty">
          <div>
            <span className="eyebrow">Personalize</span>
            <h2>Unlock AI-powered suggestions</h2>
            <p>
              Answer a few quick questions and the catalogue will reorder picks
              around your favorite genres and reading mood.
            </p>
          </div>
          <Link to="/onboarding" className="button-link">
            Set preferences
          </Link>
        </section>
      )}
      <section className="catalog-toolbar">
        <label className="search-wrap">
          <span>Search catalogue</span>
          <input
            className="search"
            placeholder="Title, author or ISBN"
            value={search}
            onChange={(event) => {
              setSearch(event.target.value);
              setPage(1);
            }}
          />
        </label>
        {!loading && count > 0 && (
          <p className="catalog-summary">
            {usingSmartSearch
              ? `${count} semantic matches`
              : `Showing ${(page - 1) * PAGE_SIZE + 1}-${Math.min(
                  page * PAGE_SIZE,
                  count,
                )} of ${count} books`}
          </p>
        )}
      </section>
      {loading && <p>Loading...</p>}
      {!loading && books.length === 0 && <p>No books found.</p>}
      {usingSmartSearch && semanticResults.length > 0 && (
        <section className="smart-search-panel">
          <span className="eyebrow">Smart search</span>
          <h2>Semantic matches for “{search}”</h2>
          <p>
            Results are ranked by meaning across title, author, category and
            description, not only exact words.
          </p>
        </section>
      )}
      <div className="book-grid">
        {usingSmartSearch
          ? semanticResults.map((item) => (
              <BookCard
                key={item.book.id}
                book={item.book}
                matchScore={item.match_score}
                why={item.why}
              />
            ))
          : books.map((book) => <BookCard key={book.id} book={book} />)}
      </div>
      {!usingSmartSearch && !loading && count > PAGE_SIZE && (
        <nav className="pagination" aria-label="Catalogue pagination">
          <button
            type="button"
            disabled={page === 1}
            onClick={() => setPage((current) => Math.max(1, current - 1))}
          >
            Previous
          </button>
          <span>
            Page {page} of {totalPages}
          </span>
          <button
            type="button"
            disabled={page >= totalPages}
            onClick={() =>
              setPage((current) => Math.min(totalPages, current + 1))
            }
          >
            Next
          </button>
        </nav>
      )}
      {!usingSmartSearch && shelves.length > 0 && (
        <section className="shelves">
          <div className="section-heading">
            <div>
              <span className="eyebrow">Personal shelf</span>
              <h2>Curated around your taste</h2>
              <p>Four AI shelf lanes based on your onboarding answers.</p>
            </div>
            <Link to="/onboarding">Retune shelf</Link>
          </div>
          <div className="shelf-grid">
            {shelves.map((shelf) => (
              <section className="shelf-card" key={shelf.label}>
                <h3>{shelf.label}</h3>
                <p>{shelf.description}</p>
                <div className="mini-book-list">
                  {shelf.items.map((item) => (
                    <Link to={`/books/${item.book.id}`} key={item.book.id}>
                      <span>{item.match_score}%</span>
                      {item.book.title}
                    </Link>
                  ))}
                </div>
              </section>
            ))}
          </div>
        </section>
      )}
      </div>
    </div>
  );
}
