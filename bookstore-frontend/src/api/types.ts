// Domain types mirroring the backend API responses.

export type Role = "CUSTOMER" | "ADMIN";

export interface User {
  id: number;
  email: string;
  full_name: string;
  role: Role;
  date_joined: string;
}

export interface Book {
  id: number;
  title: string;
  isbn: string;
  description: string;
  price: string;
  stock: number;
  in_stock: boolean;
  published_year: number | null;
  cover_image_url: string;
  category: number | null;
  category_name: string;
  authors: number[];
  author_names: string[];
  created_at: string;
}

export interface Category {
  id: number;
  name: string;
  parent: number | null;
}

export interface Author {
  id: number;
  name: string;
  bio: string;
}

export type OrderStatus = "PENDING" | "PAID" | "SHIPPED" | "CANCELLED";

export interface Paginated<T> {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
}

export interface CartItem {
  id: number;
  book: number;
  book_title: string;
  quantity: number;
  subtotal: string;
}

export interface Cart {
  id: number;
  items: CartItem[];
  total: string;
}

export interface OrderItem {
  id: number;
  book: number;
  book_title: string;
  quantity: number;
  unit_price: string;
  subtotal: string;
}

export interface Order {
  id: number;
  user_email?: string;
  status: OrderStatus;
  total: string;
  created_at: string;
  items: OrderItem[];
}

export interface DashboardData {
  total_revenue: string;
  order_count: number;
  top_books: { title: string; sold: number }[];
  revenue_by_day: { day: string; revenue: string }[];
  low_stock: { title: string; stock: number }[];
}

export interface AIRecommendation {
  book: Book;
  match_score: number;
  why: string;
}

export interface PersonalShelf {
  label: string;
  description: string;
  items: AIRecommendation[];
}

export interface BookAssistant {
  summary: string;
  best_for: string[];
  talking_points: string[];
}
