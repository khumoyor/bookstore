import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

import { checkout, fetchCart, removeFromCart } from "../api/client";
import type { Cart } from "../api/types";
import { formatPrice } from "../lib/format";

export default function CartPage() {
  const [cart, setCart] = useState<Cart | null>(null);
  const [error, setError] = useState("");
  const navigate = useNavigate();

  useEffect(() => {
    fetchCart().then(setCart);
  }, []);

  async function handleRemove(bookId: number) {
    setCart(await removeFromCart(bookId));
  }

  async function handleCheckout() {
    setError("");
    try {
      await checkout();
      navigate("/orders");
    } catch {
      setError("Checkout failed. Some items may be out of stock.");
    }
  }

  if (!cart) {
    return <p className="container">Loading...</p>;
  }

  return (
    <div className="container">
      <h1>Your cart</h1>
      {cart.items.length === 0 && <p>Your cart is empty.</p>}
      <ul className="cart-list">
        {cart.items.map((item) => (
          <li key={item.id}>
            <span>
              {item.book_title} &times; {item.quantity}
            </span>
            <span>{formatPrice(item.subtotal)}</span>
            <button className="link-button" onClick={() => handleRemove(item.book)}>
              Remove
            </button>
          </li>
        ))}
      </ul>
      {cart.items.length > 0 && (
        <div className="cart-footer">
          <strong>Total: {formatPrice(cart.total)}</strong>
          <button onClick={handleCheckout}>Checkout</button>
        </div>
      )}
      {error && <p className="error">{error}</p>}
    </div>
  );
}
