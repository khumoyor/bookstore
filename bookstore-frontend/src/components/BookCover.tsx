import type { Book } from "../api/types";

interface BookCoverProps {
  book: Book;
  large?: boolean;
}

const palettes = [
  ["#2f6f8f", "#d7a84f"],
  ["#4d6f45", "#e8c36a"],
  ["#7a4f66", "#e2b4a0"],
  ["#365f6b", "#b7d7c5"],
  ["#6a5842", "#d9b77e"],
  ["#744d35", "#96b6c5"],
];

function paletteFor(book: Book): string[] {
  const seed = Array.from(book.title).reduce(
    (total, char) => total + char.charCodeAt(0),
    book.id,
  );
  return palettes[seed % palettes.length];
}

export default function BookCover({ book, large = false }: BookCoverProps) {
  const [primary, secondary] = paletteFor(book);

  if (book.cover_image_url) {
    return (
      <img
        className={large ? "book-cover book-cover-large" : "book-cover"}
        src={book.cover_image_url}
        alt={`${book.title} cover`}
      />
    );
  }

  return (
    <div
      className={large ? "book-cover book-cover-large" : "book-cover"}
      style={{
        background: `linear-gradient(145deg, ${primary}, ${secondary})`,
      }}
      aria-label={`${book.title} cover`}
    >
      <span className="cover-title">{book.title}</span>
      <span className="cover-author">{book.author_names[0] ?? "Bookstore"}</span>
    </div>
  );
}
