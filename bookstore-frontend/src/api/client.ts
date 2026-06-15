// Typed API client. A single axios instance attaches the JWT access token
// to every request and exposes small typed functions per backend module.
import axios from "axios";

import type {
  AIRecommendation,
  Author,
  Book,
  BookAssistant,
  Cart,
  Category,
  DashboardData,
  Order,
  OrderStatus,
  Paginated,
  PersonalShelf,
  User,
} from "./types";

const ACCESS_TOKEN_KEY = "bookstore.access";
const REFRESH_TOKEN_KEY = "bookstore.refresh";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL ?? "http://127.0.0.1:8000/api",
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem(ACCESS_TOKEN_KEY);
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export function storeTokens(access: string, refresh: string): void {
  localStorage.setItem(ACCESS_TOKEN_KEY, access);
  localStorage.setItem(REFRESH_TOKEN_KEY, refresh);
}

export function clearTokens(): void {
  localStorage.removeItem(ACCESS_TOKEN_KEY);
  localStorage.removeItem(REFRESH_TOKEN_KEY);
}

export function hasToken(): boolean {
  return localStorage.getItem(ACCESS_TOKEN_KEY) !== null;
}

// --- auth ---
export async function login(email: string, password: string): Promise<void> {
  const { data } = await api.post("/auth/token/", { email, password });
  storeTokens(data.access, data.refresh);
}

export async function register(
  email: string,
  password: string,
  fullName: string,
): Promise<User> {
  const { data } = await api.post("/accounts/register/", {
    email,
    password,
    full_name: fullName,
  });
  return data;
}

export async function fetchCurrentUser(): Promise<User> {
  const { data } = await api.get("/accounts/me/");
  return data;
}

// --- catalogue ---
export interface BookQuery {
  search?: string;
  category?: number;
  min_price?: string;
  max_price?: string;
  page?: number;
}

export interface BookPayload {
  title: string;
  isbn: string;
  description: string;
  price: string;
  stock: number;
  published_year?: number | null;
  cover_image_url?: string;
  category: number;
  authors: number[];
}

export async function fetchBooks(
  query: BookQuery = {},
): Promise<Paginated<Book>> {
  const { data } = await api.get("/catalogue/books/", { params: query });
  return data;
}

export async function fetchBook(id: number): Promise<Book> {
  const { data } = await api.get(`/catalogue/books/${id}/`);
  return data;
}

export async function fetchCategories(): Promise<Category[]> {
  const { data } = await api.get<Paginated<Category> | Category[]>(
    "/catalogue/categories/",
  );
  return Array.isArray(data) ? data : data.results;
}

export async function createCategory(name: string): Promise<Category> {
  const { data } = await api.post("/catalogue/categories/", { name });
  return data;
}

export async function fetchAuthors(): Promise<Author[]> {
  const { data } = await api.get<Paginated<Author> | Author[]>(
    "/catalogue/authors/",
  );
  return Array.isArray(data) ? data : data.results;
}

export async function createAuthor(name: string): Promise<Author> {
  const { data } = await api.post("/catalogue/authors/", { name });
  return data;
}

export async function createBook(payload: BookPayload): Promise<Book> {
  const { data } = await api.post("/catalogue/books/", payload);
  return data;
}

export async function fetchRecommendations(bookId: number): Promise<Book[]> {
  const { data } = await api.get(`/recommendations/book/${bookId}/`);
  return data;
}

export async function fetchProfileRecommendations(preferences: {
  genres: string[];
  pace: string;
  mood: string;
}): Promise<Book[]> {
  const { data } = await api.get("/recommendations/profile/", {
    params: {
      genres: preferences.genres.join(","),
      pace: preferences.pace,
      mood: preferences.mood,
    },
  });
  return data;
}

export async function fetchProfileInsights(preferences: {
  genres: string[];
  pace: string;
  mood: string;
}): Promise<AIRecommendation[]> {
  const { data } = await api.get("/recommendations/profile/insights/", {
    params: {
      genres: preferences.genres.join(","),
      pace: preferences.pace,
      mood: preferences.mood,
    },
  });
  return data;
}

export async function fetchPersonalShelves(preferences: {
  genres: string[];
  pace: string;
  mood: string;
}): Promise<PersonalShelf[]> {
  const { data } = await api.get("/recommendations/shelves/", {
    params: {
      genres: preferences.genres.join(","),
      pace: preferences.pace,
      mood: preferences.mood,
    },
  });
  return data;
}

export async function fetchSmartSearch(query: string): Promise<AIRecommendation[]> {
  const { data } = await api.get("/recommendations/search/", {
    params: { q: query },
  });
  return data;
}

export async function fetchBookAssistant(bookId: number): Promise<BookAssistant> {
  const { data } = await api.get(`/recommendations/book/${bookId}/assistant/`);
  return data;
}

// --- orders ---
export async function fetchCart(): Promise<Cart> {
  const { data } = await api.get("/orders/cart/");
  return data;
}

export async function addToCart(
  bookId: number,
  quantity: number,
): Promise<Cart> {
  const { data } = await api.post("/orders/cart/", {
    book: bookId,
    quantity,
  });
  return data;
}

export async function removeFromCart(bookId: number): Promise<Cart> {
  const { data } = await api.delete("/orders/cart/", {
    data: { book: bookId },
  });
  return data;
}

export async function checkout(): Promise<Order> {
  const { data } = await api.post("/orders/checkout/");
  return data;
}

export async function fetchOrders(): Promise<Paginated<Order>> {
  const { data } = await api.get("/orders/orders/");
  return data;
}

export async function payOrder(orderId: number): Promise<Order> {
  const { data } = await api.post(`/orders/orders/${orderId}/pay/`);
  return data;
}

export async function updateOrderStatus(
  orderId: number,
  status: OrderStatus,
): Promise<Order> {
  const { data } = await api.patch(`/orders/orders/${orderId}/status/`, {
    status,
  });
  return data;
}

// --- analytics ---
export async function fetchDashboard(): Promise<DashboardData> {
  const { data } = await api.get("/analytics/dashboard/");
  return data;
}

export default api;
