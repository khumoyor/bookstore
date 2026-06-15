import { describe, expect, it } from "vitest";

import { formatDate, formatPrice, stockLabel } from "./format";

describe("formatPrice", () => {
  it("formats decimal strings", () => {
    expect(formatPrice("20")).toBe("\u20ac20.00");
    expect(formatPrice("15.5")).toBe("\u20ac15.50");
  });

  it("handles invalid input", () => {
    expect(formatPrice("abc")).toBe("\u20ac0.00");
  });

  it("accepts a custom currency", () => {
    expect(formatPrice(9.99, "$")).toBe("$9.99");
  });
});

describe("formatDate", () => {
  it("shortens an ISO timestamp", () => {
    expect(formatDate("2026-01-15T12:30:00Z")).toBe("2026-01-15");
  });

  it("returns the input when it is not a date", () => {
    expect(formatDate("not-a-date")).toBe("not-a-date");
  });
});

describe("stockLabel", () => {
  it("describes stock levels", () => {
    expect(stockLabel(0)).toBe("Out of stock");
    expect(stockLabel(3)).toBe("Only 3 left");
    expect(stockLabel(10)).toBe("In stock");
  });
});
