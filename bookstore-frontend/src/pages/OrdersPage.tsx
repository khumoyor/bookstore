import { useEffect, useState } from "react";

import { fetchOrders, payOrder } from "../api/client";
import type { Order } from "../api/types";
import { formatDate, formatPrice } from "../lib/format";

export default function OrdersPage() {
  const [orders, setOrders] = useState<Order[]>([]);
  const [message, setMessage] = useState("");

  useEffect(() => {
    fetchOrders().then((page) => setOrders(page.results));
  }, []);

  async function handlePay(order: Order) {
    const updated = await payOrder(order.id);
    setOrders((current) =>
      current.map((item) => (item.id === updated.id ? updated : item)),
    );
    setMessage(`Order #${updated.id} has been paid.`);
  }

  return (
    <div className="container">
      <h1>Order history</h1>
      {message && <p className="message">{message}</p>}
      {orders.length === 0 && <p>You have no orders yet.</p>}
      {orders.map((order) => (
        <div key={order.id} className="order">
          <header>
            <span>Order #{order.id}</span>
            <span>{formatDate(order.created_at)}</span>
            <span className="badge">{order.status}</span>
            <strong>{formatPrice(order.total)}</strong>
          </header>
          <ul>
            {order.items.map((item) => (
              <li key={item.id}>
                {item.book_title} &times; {item.quantity} &mdash;{" "}
                {formatPrice(item.subtotal)}
              </li>
            ))}
          </ul>
          {order.status === "PENDING" && (
            <button type="button" onClick={() => handlePay(order)}>
              Pay now
            </button>
          )}
        </div>
      ))}
    </div>
  );
}
