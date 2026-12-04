# DQ Aesthetic: salon platform demo

Django 5 · SQLite (PostgreSQL-ready via `DB_ENGINE=postgres` env vars) · vanilla JS/CSS.
All salon content, prices and people are **fictional demo data** until the real details are confirmed.

## Run locally
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo      # safe to re-run; loads demo content and stock gallery inspiration
python manage.py runserver
```
Open http://127.0.0.1:8000/

| Role | Username | Password |
|---|---|---|
| Admin | `admin_demo` | `DQAdmin#2026` |
| Customer | `demo_customer` | `DQCustomer#2026` |

(Demo passwords are for local use only. Change them before any real deployment.)

## Replacing demo content
- Salon name, phone, address, hours, map link, announcement: **Site settings** and **Business hours** (`/django-admin/` for now; the custom admin panel arrives in Phase 4).
- Services, categories, offers, gallery, staff, testimonials, FAQs: all database-driven.
- Public photography sources, placeholder audit, and assets still needed from the salon: [`static/images/credits.md`](static/images/credits.md).
- Stock gallery photos are inspiration only, not DQ client results. Staff portraits need publication approval before being added to their static slots; upload consented client photos through the Gallery admin.

## Environment variables
`DJANGO_SECRET_KEY`, `DJANGO_DEBUG` (1/0), `DJANGO_ALLOWED_HOSTS`, `DB_ENGINE`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`.

## Tests
`python manage.py test`

## Build status
- [x] Phase 1: project, auth, roles, base templates
- [x] Phase 2: public site (home, about, services, gallery, offers, contact + enquiries)
- [ ] Phase 3: customer portal and booking engine
- [ ] Phase 4: admin panel
- [ ] Phase 5: billing and invoices
- [ ] Phase 6: polish, docs
