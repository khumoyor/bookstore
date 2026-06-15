import { Link } from "react-router-dom";

import { useAuth } from "../auth/AuthContext";

export default function Navbar() {
  const { user, logout } = useAuth();
  return (
    <nav className="navbar">
      <Link to="/" className="brand">
        Bookstore
      </Link>
      <div className="nav-links">
        <Link to="/">Catalogue</Link>
        {user && <Link to="/cart">Cart</Link>}
        {user && <Link to="/orders">Orders</Link>}
        {user?.role === "ADMIN" && <Link to="/dashboard">Dashboard</Link>}
        {user ? (
          <>
            <span className="nav-user">{user.email}</span>
            <button onClick={logout} className="link-button">
              Log out
            </button>
          </>
        ) : (
          <>
            <Link to="/login">Log in</Link>
            <Link to="/register">Register</Link>
          </>
        )}
      </div>
    </nav>
  );
}
