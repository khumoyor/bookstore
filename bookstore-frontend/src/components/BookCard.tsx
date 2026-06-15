import { Link } from "react-router-dom";

import type { Book } from "../api/types";
import { formatPrice, stockLabel } from "../lib/format";
import BookCover from "./BookCover";

interface BookCardProps {
  book: Book;
  matchScore?: number;
  why?: string;
}

export default function BookCard({ book, matchScore, why }: BookCardProps) {
  return (
    <article className="book-card">
      {matchScore !== undefined && (
        <div className="match-score">
          <span>{matchScore}%</span>
          <small>match</small>
        </div>
      )}
      <Link to={`/books/${book.id}`} className="book-cover-link">
        <BookCover book={book} />
      </Link>
      <Link to={`/books/${book.id}`} className="book-title">
        {book.title}
      </Link>
      {book.category_name && (
        <span className="category-pill">{book.category_name}</span>
      )}
      <p className="book-authors">{book.author_names.join(", ")}</p>
      <p className="book-meta">
        <span className="price">{formatPrice(book.price)}</span>
        <span className={book.in_stock ? "stock" : "stock stock-empty"}>
          {stockLabel(book.stock)}
        </span>
      </p>
      {why && <p className="why-note">{why}</p>}
    </article>
  );
}
