# LawDesk API — Quickstart
> A lightweight case management app for small-scale legal practitioners in Uganda.

## Setup
```bash
    python3 -m venv .venv && source .venv/bin/activate
    pip install "Django>=5" djangorestframework djoser djangorestframework-simplejwt django-cors-headers psycopg[binary] python-dotenv drf-spectacular django-filter
    python manage.py migrate
    python manage.py createsuperuser
    python manage.py runserver
```
## Auth
* `POST /auth/jwt/create` → `{access, refresh}`
* Use header: `Authorization: Bearer <access>`
## Core Endpoints
* `GET/POST /api/cases/`
* `GET /api/cases/{id}/`
* `POST /api/cases/{id}/notes/`
* `GET /api/cases/{id}/notes/list/`
* `PATCH /api/cases/{id}/status/` → `{"status":"OPEN|ADJOURNED|CLOSED|PENDING"}`
* `POST /api/cases/{id}/quick_note/`
* `GET/PATCH/DELETE /api/notes/{id}/`

**Query helpers:**
* `?search=<client_or_case_number>`
* `?status=OPEN`
* `?next_hearing_date__gte=YYYY-MM-DD`
* `?ordering=next_hearing_date`
* `?page_size=10`
## Docs
* Swagger: `/swagger/`
* Redoc: `/redoc/`
* Schema: `/schema/`
## Seed demo data
```bash
 python manage.py seed_demo
```