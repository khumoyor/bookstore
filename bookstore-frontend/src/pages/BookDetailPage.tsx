import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";

import {
  addToCart,
  fetchBook,
  fetchBookAssistant,
  fetchRecommendations,
} from "../api/client";
import type { Book, BookAssistant } from "../api/types";
import BookCard from "../components/BookCard";
import BookCover from "../components/BookCover";
import { useAuth } from "../auth/AuthContext";
import { formatPrice, stockLabel } from "../lib/format";

export default function BookDetailPage() {
  const { id } = useParams();
  const bookId = Number(id);
  const { user } = useAuth();
  const [book, setBook] = useState<Book | null>(null);
  const [recommended, setRecommended] = useState<Book[]>([]);
  const [assistant, setAssistant] = useState<BookAssistant | null>(null);
  const [message, setMessage] = useState("");

  useEffect(() => {
    fetchBook(bookId).then(setBook);
    fetchRecommendations(bookId).then(setRecommended);
    fetchBookAssistant(bookId).then(setAssistant);
  }, [bookId]);

  async function handleAdd() {
    await addToCart(bookId, 1);
    setMessage("Added to cart.");
  }

  if (!book) {
    return <p className="container">Loading...</p>;
  }

  return (
    <div className="container">
      <section className="book-detail">
        <BookCover book={book} large />
        <div>
          <h1>{book.title}</h1>
          <p className="book-authors">{book.author_names.join(", ")}</p>
          <p>{book.description}</p>
          <p>
            <span className="price">{formatPrice(book.price)}</span> &middot;{" "}
            {stockLabel(book.stock)}
          </p>
          {user && book.in_stock && (
            <button onClick={handleAdd}>Add to cart</button>
          )}
          {message && <p className="message">{message}</p>}
        </div>
      </section>

      {assistant && (
        <section className="assistant-panel">
          <div>
            <span className="eyebrow">AI reading assistant</span>
            <h2>Before you read</h2>
            <p>{assistant.summary}</p>
          </div>
          <div className="assistant-grid">
            <section>
              <h3>Best for</h3>
              <ul>
                {assistant.best_for.map((item) => (
                  <li key={item}>{item}</li>
                ))}
              </ul>
            </section>
            <section>
              <h3>Why it matches</h3>
              <ul>
                {assistant.talking_points.map((item) => (
                  <li key={item}>{item}</li>
                ))}
              </ul>
            </section>
          </div>
        </section>
      )}

      {recommended.length > 0 && (
        <section className="related-section">
          <span className="eyebrow">Similar vectors</span>
          <h2>You may also like</h2>
          <div className="book-grid">
            {recommended.map((item) => (
              <BookCard key={item.id} book={item} />
            ))}
          </div>
        </section>
      )}
    </div>
  );
}
