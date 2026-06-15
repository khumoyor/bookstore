# Online Bookstore Information System — Backend

Backend for the master's thesis *"Evaluation of AI-Assisted Software
Development in the Creation of an Online Bookstore Information System"*.

It is a Django + Django REST Framework API implementing the five modules
defined in Chapter 2 of the thesis: **accounts** (authentication and users),
**catalogue** (books, authors, categories), **orders** (cart and checkout),
**recommendations** (content-based recommender), and **analytics** (admin
dashboard).

The technology stack is chosen to support the thesis measurement toolchain:
Python so that **Radon** can compute cyclomatic complexity and the
maintainability index directly on the production code, and a clean module
separation so that coverage and complexity can be reported per module.

## 1. Requirements

- Python 3.11+
- PostgreSQL 13+ (optional — SQLite is used automatically if `DB_NAME` is unset)

## 2. Setup

```bash
python -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                 # then edit values
python manage.py migrate
python manage.py seed_data           # optional sample data + demo users
python manage.py runserver
```

The API is then served at `http://127.0.0.1:8000/api/`.

Demo users created by `seed_data`:
- admin: `admin@example.com` / `admin-pw-12345`
- customer: `customer@example.com` / `customer-pw-123`

## 3. Key API endpoints

| Method | Path | Purpose |
|--------|------|---------|
| POST | `/api/accounts/register/` | Register a customer (FR-1) |
| POST | `/api/auth/token/` | Obtain a JWT access/refresh token |
| GET  | `/api/catalogue/books/` | Browse, search (`?search=`), filter (`?category=`, `?min_price=`) |
| POST | `/api/orders/cart/` | Add a book to the cart (FR-5) |
| POST | `/api/orders/checkout/` | Place an order (FR-6) |
| GET  | `/api/orders/orders/` | Order history (FR-7) |
| GET  | `/api/recommendations/book/<id>/` | Content-based recommendations (FR-9) |
| GET  | `/api/analytics/dashboard/` | Admin dashboard (FR-12, admin only) |

## 4. Reproducing the thesis measurements

All measurements below are run from the project root. These are the commands
that produce the figures reported in Chapter 3 of the thesis.

**Cyclomatic complexity and maintainability index (Radon):**
```bash
radon cc accounts catalogue orders recommendations analytics config -a -s
radon mi accounts catalogue orders recommendations analytics config -s
```

**Test coverage (coverage.py + pytest):**
```bash
coverage run -m pytest
coverage report -m
coverage xml          # produces coverage.xml for SonarQube
```

**Lines of code (cloc):**
```bash
cloc accounts catalogue orders recommendations analytics config --not-match-d=migrations
```

**Cross-check (no external tools, standard library only):**
```bash
python tools/metrics.py
```

**SonarQube** (cross-language analysis, code smells, defects):
```bash
# with a running SonarQube server and sonar-scanner on PATH
sonar-scanner
```
Configuration is in `sonar-project.properties`; it imports `coverage.xml`.

**Development time** is taken from your own time-tracking record and
cross-checked against the Git commit history:
```bash
git log --pretty=format:"%h %ad %s" --date=iso
```

> Note: run these tools in your own environment. The thesis tables must be
> filled with the values you obtain locally; do not rely on figures from any
> other machine.

## 5. Tests

```bash
pytest
```
The suite covers registration and roles, catalogue browsing/search/filtering
and access control, the checkout transaction (including stock validation and
rollback), the recommender, and dashboard authorisation.
