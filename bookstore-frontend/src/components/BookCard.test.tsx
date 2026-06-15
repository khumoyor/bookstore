import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it } from "vitest";

import type { Book } from "../api/types";
import BookCard from "./BookCard";

const book: Book = {
  id: 1,
  title: "The Sea",
  isbn: "1111111111111",
  description: "A novel.",
  price: "20.00",
  stock: 3,
  in_stock: true,
  published_year: 2020,
  cover_image_url: "",
  category: 1,
  category_name: "Fiction",
  authors: [1],
  author_names: ["Jane Doe"],
  created_at: "2026-01-01T00:00:00Z",
};

describe("BookCard", () => {
  it("renders the title, author, price and stock label", () => {
    render(
      <MemoryRouter>
        <BookCard book={book} />
      </MemoryRouter>,
    );
    expect(screen.getAllByText("The Sea").length).toBeGreaterThan(0);
    expect(screen.getAllByText("Jane Doe").length).toBeGreaterThan(0);
    expect(screen.getByText("\u20ac20.00")).toBeInTheDocument();
    expect(screen.getByText("Only 3 left")).toBeInTheDocument();
  });
});
