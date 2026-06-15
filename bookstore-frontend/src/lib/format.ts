// Small pure helpers used across the UI. Kept free of React so they can be
// unit-tested directly (and contribute to frontend test coverage).

/** Format a decimal string amount as a price with a currency symbol. */
export function formatPrice(amount: string | number, currency = "\u20ac"): string {
  const value = typeof amount === "number" ? amount : Number.parseFloat(amount);
  if (Number.isNaN(value)) {
    return `${currency}0.00`;
  }
  return `${currency}${value.toFixed(2)}`;
}

/** Format an ISO date string as a short, locale-independent date. */
export function formatDate(iso: string): string {
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) {
    return iso;
  }
  return date.toISOString().slice(0, 10);
}

/** Return a short, human-readable stock label for a book. */
export function stockLabel(stock: number): string {
  if (stock <= 0) {
    return "Out of stock";
  }
  if (stock < 5) {
    return `Only ${stock} left`;
  }
  return "In stock";
}
