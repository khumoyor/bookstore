import { useState, type FormEvent } from "react";
import { useNavigate } from "react-router-dom";
import axios from "axios";

import { register } from "../api/client";
import { useAuth } from "../auth/AuthContext";

function formatRegistrationError(error: unknown): string {
  if (!axios.isAxiosError(error) || !error.response?.data) {
    return "Registration failed. Check the form and try again.";
  }

  const data = error.response.data as Record<string, string[] | string>;
  const messages = Object.entries(data).flatMap(([field, value]) => {
    const label = field.replace(/_/g, " ");
    const details = Array.isArray(value) ? value : [value];
    return details.map((message) => `${label}: ${message}`);
  });

  return messages.join(" ") || "Registration failed. Check the form and try again.";
}

export default function RegisterPage() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    setError("");
    try {
      await register(email, password, fullName);
      await login(email, password);
      navigate("/onboarding");
    } catch (error) {
      setError(formatRegistrationError(error));
    }
  }

  return (
    <div className="container narrow">
      <h1>Register</h1>
      <form onSubmit={handleSubmit} className="form">
        <input
          placeholder="Full name"
          value={fullName}
          onChange={(e) => setFullName(e.target.value)}
        />
        <input
          type="email"
          placeholder="Email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          required
        />
        <input
          type="password"
          placeholder="Password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          required
        />
        {error && <p className="error">{error}</p>}
        <button type="submit">Create account</button>
      </form>
    </div>
  );
}
