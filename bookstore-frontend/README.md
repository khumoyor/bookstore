# Online Bookstore Information System — Frontend

React + TypeScript single-page application (built with Vite) for the master's
thesis bookstore system. It consumes the Django REST API and implements the
catalogue, book detail with content-based recommendations, cart and checkout,
order history, authentication, and the administrator dashboard.

It is a separate codebase from the backend so that its quality can be measured
independently with SonarQube (JavaScript/TypeScript), as described in the
thesis evaluation framework.

## 1. Requirements

- Node.js 18+ and npm
- A running backend API (see the backend README); set its URL in `.env`

## 2. Setup

```bash
npm install
cp .env.example .env        # set VITE_API_URL to your backend
npm run dev                 # development server on http://localhost:5173
npm run build               # production build (also type-checks)
```

## 3. Tests and coverage

```bash
npm run test                # run the unit/component tests (Vitest)
npm run coverage            # run tests and produce coverage/lcov.info
```

## 4. Reproducing the thesis measurements

The frontend metrics for Chapter 3 are produced with SonarQube, which reads
the coverage report generated above:

```bash
npm run coverage            # creates coverage/lcov.info
sonar-scanner               # uses sonar-project.properties
```

> Run these in your own environment and record the values you obtain.

## 5. Project structure

```
src/
  api/         typed API client and domain types
  auth/        authentication context
  components/  reusable UI components (Navbar, BookCard, ProtectedRoute)
  pages/       one component per route
  lib/         pure helpers (with unit tests)
```
