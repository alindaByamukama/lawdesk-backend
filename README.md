# LawDesk API
> A lightweight case management backend for small-scale legal practitioners in Uganda.

---

## Prerequisites

- Python 3.12+
- PostgreSQL running locally

---

## Setup

### 1. Clone and create virtual environment
```bash
git clone <repo-url>
cd lawdesk-api
python3 -m venv .venv && source .venv/bin/activate
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Create a `.env` file in the project root
```dotenv
DB_NAME=lawdesk
DB_USER=lawdesk
DB_PASSWORD=your_password
DB_HOST=127.0.0.1
DB_PORT=5432
DJANGO_SECRET=dev-secret-change-me
DJANGO_DEBUG=1
```

### 4. Set up the database
```bash
python manage.py migrate
python manage.py createsuperuser
```

### 5. Seed demo data (optional)
```bash
python manage.py seed_demo
```
> Note: seed data is attached to the first user in the database.
> Log in as that user to see seeded cases.

### 6. Run the server
```bash
python manage.py runserver
```

---

## Interactive API Docs

| Interface | URL |
|-----------|-----|
| Swagger UI | http://localhost:8000/swagger/ |
| Redoc | http://localhost:8000/redoc/ |
| OpenAPI Schema | http://localhost:8000/schema/ |

---

## Manual Test Walkthrough (Swagger)

A quick end-to-end smoke test you can run in the browser via Swagger UI.

### Step 1 — Get a token
`POST /auth/jwt/create/`
```json
{
  "username": "your_username",
  "password": "your_password"
}
```
Copy the `access` value from the response.

### Step 2 — Authorize
Click **Authorize** (top right of Swagger UI), paste the access token, click **Authorize**.

> Tokens expire after a short period. If you get `token_not_valid`, repeat Step 1
> or use `POST /auth/jwt/refresh/` with your `refresh` token to get a new access token.

### Step 3 — Create a case
`POST /api/cases/`
```json
{
  "client_name": "A. Kiggundu",
  "case_number": "LD-003",
  "court": "High Court Civil Division",
  "status": "OPEN",
  "next_hearing_date": "2026-05-10"
}
```
Note the `id` in the response.

### Step 4 — Add a quick note
`POST /api/cases/{id}/quick_note/`
```json
{
  "body": "Initial consultation done. Client to provide land title documents."
}
```

### Step 5 — List your cases
`GET /api/cases/`

You should see the case you just created. Cases are scoped to the authenticated user.

### Step 6 — Filter by status
`GET /api/cases/?status=OPEN`

### Step 7 — Update case status
`PATCH /api/cases/{id}/status/`
```json
{
  "status": "ADJOURNED"
}
```

---

## Auth

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/auth/jwt/create/` | POST | Login → returns `access` + `refresh` tokens |
| `/auth/jwt/refresh/` | POST | Refresh expired access token |
| `/auth/users/` | POST | Register a new user |

Use header: `Authorization: Bearer <access_token>`

---

## Core Endpoints

### Cases
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/cases/` | GET | List your cases |
| `/api/cases/` | POST | Create a new case |
| `/api/cases/{id}/` | GET | Retrieve a case |
| `/api/cases/{id}/status/` | PATCH | Update case status |

### Notes
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/cases/{id}/notes/` | POST | Add a note to a case |
| `/api/cases/{id}/notes/list/` | GET | List all notes for a case |
| `/api/cases/{id}/quick_note/` | POST | Add a quick note |
| `/api/notes/{id}/` | GET/PATCH/DELETE | Note detail, edit, delete |

### Query helpers
| Parameter | Example | Description |
|-----------|---------|-------------|
| `search` | `?search=Kiggundu` | Search by client name or case number |
| `status` | `?status=OPEN` | Filter by status |
| `next_hearing_date__gte` | `?next_hearing_date__gte=2026-05-01` | Hearings from date |
| `next_hearing_date__lte` | `?next_hearing_date__lte=2026-05-31` | Hearings up to date |
| `ordering` | `?ordering=next_hearing_date` | Sort results |
| `page_size` | `?page_size=10` | Pagination |

---

## Status Values

| Status | Meaning |
|--------|---------|
| `OPEN` | Active matter |
| `ADJOURNED` | Hearing postponed |
| `PENDING` | Awaiting action |
| `CLOSED` | Matter concluded |

## Known Limitations

### Session persistence
Streamlit's `st.session_state` does not survive a full browser page refresh.
Refreshing the browser will clear the JWT token and return the user to the
landing page. This is a known Streamlit limitation.

**Workaround:** Users should avoid refreshing the browser mid-session.
Navigate using the in-app buttons instead.

**Future consideration:** Migrating to a more robust frontend (e.g. Next.js)
would allow token storage in httpOnly cookies or localStorage, enabling
persistent sessions across refreshes.