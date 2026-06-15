import { useEffect, useState, type FormEvent } from "react";

import {
  createAuthor,
  createBook,
  createCategory,
  fetchAuthors,
  fetchCategories,
  fetchDashboard,
  fetchOrders,
  updateOrderStatus,
} from "../api/client";
import type { Author, Category, DashboardData, Order, OrderStatus } from "../api/types";
import { formatPrice } from "../lib/format";

const STATUSES: OrderStatus[] = ["PENDING", "PAID", "SHIPPED", "CANCELLED"];

const EMPTY_BOOK_FORM = {
  title: "",
  isbn: "",
  description: "",
  price: "",
  stock: "10",
  publishedYear: "",
  coverImageUrl: "",
  categoryId: "",
  newCategory: "",
  authorName: "",
};

export default function DashboardPage() {
  const [data, setData] = useState<DashboardData | null>(null);
  const [orders, setOrders] = useState<Order[]>([]);
  const [categories, setCategories] = useState<Category[]>([]);
  const [authors, setAuthors] = useState<Author[]>([]);
  const [bookForm, setBookForm] = useState(EMPTY_BOOK_FORM);
  const [message, setMessage] = useState("");
  const [bookError, setBookError] = useState("");

  useEffect(() => {
    fetchDashboard().then(setData);
    fetchOrders().then((page) => setOrders(page.results));
    fetchCategories().then(setCategories);
    fetchAuthors().then(setAuthors);
  }, []);

  async function handleStatusChange(order: Order, status: OrderStatus) {
    const updated = await updateOrderStatus(order.id, status);
    setOrders((current) =>
      current.map((item) => (item.id === updated.id ? updated : item)),
    );
    setMessage(`Order #${updated.id} moved to ${updated.status}.`);
  }

  function updateBookField(field: keyof typeof EMPTY_BOOK_FORM, value: string) {
    setBookForm((current) => ({ ...current, [field]: value }));
  }

  async function handleCreateBook(event: FormEvent) {
    event.preventDefault();
    setBookError("");
    setMessage("");

    try {
      let categoryId = Number(bookForm.categoryId);
      const categoryName = bookForm.newCategory.trim();
      if (categoryName) {
        const existingCategory = categories.find(
          (category) => category.name.toLowerCase() === categoryName.toLowerCase(),
        );
        const category = existingCategory ?? (await createCategory(categoryName));
        categoryId = category.id;
        if (!existingCategory) {
          setCategories((current) => [...current, category]);
        }
      }

      const authorName = bookForm.authorName.trim();
      const existingAuthor = authors.find(
        (author) => author.name.toLowerCase() === authorName.toLowerCase(),
      );
      const author = existingAuthor ?? (await createAuthor(authorName));
      if (!existingAuthor) {
        setAuthors((current) => [...current, author]);
      }

      const created = await createBook({
        title: bookForm.title.trim(),
        isbn: bookForm.isbn.trim(),
        description: bookForm.description.trim(),
        price: bookForm.price,
        stock: Number(bookForm.stock),
        published_year: bookForm.publishedYear
          ? Number(bookForm.publishedYear)
          : null,
        cover_image_url: bookForm.coverImageUrl.trim(),
        category: categoryId,
        authors: [author.id],
      });

      setBookForm(EMPTY_BOOK_FORM);
      setMessage(`Book "${created.title}" added to catalogue.`);
    } catch {
      setBookError("Book could not be added. Check ISBN, category and required fields.");
    }
  }

  if (!data) {
    return <p className="container">Loading...</p>;
  }

  return (
    <div className="container">
      <h1>Admin dashboard</h1>
      <div className="cards">
        <div className="card">
          <span className="card-label">Total revenue</span>
          <span className="card-value">{formatPrice(data.total_revenue)}</span>
        </div>
        <div className="card">
          <span className="card-label">Orders</span>
          <span className="card-value">{data.order_count}</span>
        </div>
      </div>

      <h2>Best-selling books</h2>
      <ul>
        {data.top_books.map((row) => (
          <li key={row.title}>
            {row.title} &mdash; {row.sold} sold
          </li>
        ))}
      </ul>

      <h2>Low stock</h2>
      <ul>
        {data.low_stock.map((row) => (
          <li key={row.title}>
            {row.title} - {row.stock} left
          </li>
        ))}
      </ul>

      <h2>Add book</h2>
      <form className="admin-book-form" onSubmit={handleCreateBook}>
        <input
          placeholder="Title"
          value={bookForm.title}
          onChange={(event) => updateBookField("title", event.target.value)}
          required
        />
        <input
          placeholder="ISBN"
          maxLength={13}
          value={bookForm.isbn}
          onChange={(event) => updateBookField("isbn", event.target.value)}
          required
        />
        <input
          placeholder="Author name"
          value={bookForm.authorName}
          onChange={(event) => updateBookField("authorName", event.target.value)}
          required
        />
        <select
          value={bookForm.categoryId}
          onChange={(event) => updateBookField("categoryId", event.target.value)}
          required={!bookForm.newCategory.trim()}
        >
          <option value="">Select category</option>
          {categories.map((category) => (
            <option key={category.id} value={category.id}>
              {category.name}
            </option>
          ))}
        </select>
        <input
          placeholder="New category"
          value={bookForm.newCategory}
          onChange={(event) => updateBookField("newCategory", event.target.value)}
        />
        <input
          placeholder="Price"
          value={bookForm.price}
          onChange={(event) => updateBookField("price", event.target.value)}
          required
        />
        <input
          type="number"
          min="0"
          placeholder="Stock"
          value={bookForm.stock}
          onChange={(event) => updateBookField("stock", event.target.value)}
          required
        />
        <input
          type="number"
          placeholder="Published year"
          value={bookForm.publishedYear}
          onChange={(event) => updateBookField("publishedYear", event.target.value)}
        />
        <input
          className="full-span"
          placeholder="Cover image URL"
          value={bookForm.coverImageUrl}
          onChange={(event) => updateBookField("coverImageUrl", event.target.value)}
        />
        <textarea
          className="full-span"
          placeholder="Description"
          value={bookForm.description}
          onChange={(event) => updateBookField("description", event.target.value)}
        />
        {bookError && <p className="error full-span">{bookError}</p>}
        <button type="submit">Add book</button>
      </form>

      <h2>Order management</h2>
      {message && <p className="message">{message}</p>}
      <div className="admin-orders">
        {orders.map((order) => (
          <article key={order.id} className="order admin-order">
            <header>
              <span>Order #{order.id}</span>
              <span>{order.user_email}</span>
              <strong>{formatPrice(order.total)}</strong>
            </header>
            <label>
              Status
              <select
                value={order.status}
                onChange={(event) =>
                  handleStatusChange(order, event.target.value as OrderStatus)
                }
              >
                {STATUSES.map((status) => (
                  <option key={status} value={status}>
                    {status}
                  </option>
                ))}
              </select>
            </label>
          </article>
        ))}
      </div>
    </div>
  );
}
