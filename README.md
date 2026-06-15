# Online Bookstore Information System

Complete system delivered with the master's thesis
*"Evaluation of AI-Assisted Software Development in the Creation of an Online Bookstore Information System."*

Two coordinated codebases:
- **`bookstore-backend/`** — Django + Django REST Framework (Python).
- **`bookstore-frontend/`** — React + TypeScript SPA (Vite).

There are two ways to run the system locally. Pick one.

---

## OPTION 1 — Docker (one command, recommended)

**Prerequisite:** install Docker Desktop — https://www.docker.com/products/docker-desktop/

From this directory:

```bash
docker compose up --build
```

That's it. The first run takes a few minutes (downloads images, installs dependencies). When the logs settle, open:

- Frontend: http://localhost:5173
- Backend API: http://localhost:8000/api/
- Django admin: http://localhost:8000/admin/

**Demo accounts** (created automatically on first start):
- Admin: `admin@example.com` / `admin-pw-12345`
- Customer: `customer@example.com` / `customer-pw-123`

Stop with `Ctrl + C`, or remove containers with `docker compose down`.

---

## OPTION 2 — without Docker (Python + Node directly)

**Prerequisites:**
- Python 3.11+ (https://www.python.org/downloads/)
- Node.js 18+ (https://nodejs.org/)

### Backend

```bash
cd bookstore-backend
python -m venv .venv
# Windows:  .venv\Scripts\activate
# Mac/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env             # Windows: copy .env.example .env
python manage.py migrate
python manage.py seed_data
python manage.py runserver
```
Backend now serves on http://localhost:8000/.

### Frontend (in a separate terminal)

```bash
cd bookstore-frontend
npm install
npm run dev
```
Frontend now serves on http://localhost:5173/.

---

## Taking the measurements for Chapter 3

The thesis evaluation uses Radon (Python), SonarQube (TypeScript), coverage.py and pytest. A helper script runs the Python side automatically.

### Backend metrics

In `bookstore-backend/` with the virtual environment active (Option 2) **or**
inside the running backend container (Option 1, `docker compose exec backend bash`):

```bash
python run_measurements.py
```

Produces `measurements_report.txt` with cyclomatic complexity, maintainability
index, raw size, the lightweight cross-check and the pytest + coverage report.

### Frontend metrics

In `bookstore-frontend/`:

```bash
npm run coverage
```

Prints a coverage table in the console and writes `coverage/lcov.info` (used by
SonarQube if you configure it).

### Development time

Use your own time log per module plus the Git history if available:

```bash
git log --pretty=format:"%h %ad %s" --date=iso
```

---

## What to send back to the thesis author / supervisor

When the measurements are done, hand over:

1. `bookstore-backend/measurements_report.txt`
2. The frontend coverage table (text or screenshot)
3. Time logged per module (hours)
4. UI screenshots (catalogue, book detail, cart, orders, dashboard)

These are the inputs for Tables 3.1, 3.2 and 3.3 in Chapter 3 of the thesis.
