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

Sign in at http://127.0.0.1:8000/accounts/login/. The demo admin signs in there and is redirected to the custom admin panel at `/admin-panel/`. `/django-admin/` is Django's separate maintenance interface and requires a Django staff/superuser account; the demo admin account is not a superuser.

| Role | Username | Password |
|---|---|---|
| Admin | `admin_demo` | `DQAdmin#2026` |
| Customer | `demo_customer` | `DQCustomer#2026` |

(Demo passwords are for local use only. Change them before any real deployment.)

Run `seed_demo` against the same database used by the server. It creates demo accounts and sample records on first setup; it does not reset passwords on existing accounts.

## Replacing demo content
- Sign in as `admin_demo` at `/accounts/login/` to use the custom salon panel at `/admin-panel/`. It manages appointments, customers, services, categories, offers, staff, inventory and academy content.
- `/django-admin/` is a separate Django maintenance interface and requires a Django staff/superuser account. Use it for **Site settings**, **Business hours**, **Gallery**, **Testimonials**, **FAQs** and other registered Django models.
- Saved active services, categories, offers and gallery items feed their public pages; bookable services and current offers also feed the client booking/portal views. Contact details and branding come from **Site settings**, falling back to `BRAND_DEFAULTS`; business hours, FAQs and testimonials are database-driven.
- Demo photos are stored in `static/images/demo/` and copied to `media/demo/` by `seed_demo`, so the same images appear in admin previews and public cards. Re-running the command fills demo/legacy image slots but preserves non-demo uploads.
- Public staff cards use clearly labelled demo portraits; other staff uploads stay hidden until publication is approved. Demo gallery images are stock inspiration, never DQ client results. The contact image is a labelled stock interior, not the salon premises.
- Public photography sources, photo notes, placeholder audit, and images still needed from the salon: [`static/images/credits.md`](static/images/credits.md).
- Stock gallery photos are inspiration only, not DQ client results. Upload consented client photos through Gallery in `/django-admin/`.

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
