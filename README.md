# DQ Aesthetic salon platform

A Django salon website with public service, gallery and offers pages, customer accounts and bookings, and a custom salon-admin panel. Salon details, prices, staff, testimonials and gallery content in the starter database are **fictional demo content**. Replace them with approved business information before launch.

## Run locally

Use Python 3.10 or later.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

Open http://127.0.0.1:8000/.

The demo accounts are for local development only:

| Role | Username | Password |
|---|---|---|
| Admin | `admin_demo` | `DQAdmin#2026` |
| Customer | `demo_customer` | `DQCustomer#2026` |

Sign in at `/accounts/login/`. The demo admin is redirected to `/admin-panel/`; `/django-admin/` is a separate Django maintenance interface and requires a Django superuser. **Never use the published demo credentials on a live site.**

`seed_demo` is safe to re-run against a development database. It creates demo users and records on first setup, fills demo/legacy image slots, and preserves non-demo uploads. It does not reset passwords on existing accounts.

## Managing content

- The custom panel at `/admin-panel/` manages appointments, customers, services, categories, offers, staff, inventory and academy content.
- `/django-admin/` manages Site settings, business hours, gallery items, testimonials, FAQs and other registered Django models.
- Active services, categories, offers and gallery items feed the public pages; bookable services and current offers also feed the customer portal.
- Branding and contact details come from Site settings, falling back to `BRAND_DEFAULTS`.
- Demo photos are stock inspiration, not actual staff, salon premises or client results. Public photography sources and content needing replacement are listed in [`static/images/credits.md`](static/images/credits.md).

## Hosting on Render

The steps below are a starter production deployment using a Render web service, Render PostgreSQL, and an S3-compatible bucket (AWS S3 or Cloudflare R2) for uploaded images. The app serves collected static assets with WhiteNoise. Configure object storage before launch: Render's local filesystem is temporary, and the project's media files must persist between deploys.

### 1. Prepare the repository

1. Push this project to a GitHub repository.
2. In Render, create a PostgreSQL database and a Web Service connected to that repository.
3. Use the repository root as the service root directory.
4. Set the build command to:

   ```bash
   pip install -r requirements.txt && python manage.py collectstatic --no-input
   ```

5. Set the start command to:

   ```bash
   python manage.py migrate --no-input && gunicorn config.wsgi:application --bind 0.0.0.0:$PORT
   ```

   If your Render plan provides a pre-deploy command, run `python manage.py migrate --no-input` there instead of on each service start.

### 2. Add environment variables

Set these in the Render Web Service's Environment page. Use the database's **internal** connection details, and use Render's secret generator for `DJANGO_SECRET_KEY`.

| Variable | Value |
|---|---|
| `DJANGO_SECRET_KEY` | A newly generated, private Django secret key |
| `DJANGO_DEBUG` | `0` |
| `DJANGO_ALLOWED_HOSTS` | Your service hostname only, e.g. `your-app.onrender.com` (no `https://`) |
| `DB_ENGINE` | `postgres` |
| `DB_NAME` | Render PostgreSQL database name |
| `DB_USER` | Render PostgreSQL user |
| `DB_PASSWORD` | Render PostgreSQL password |
| `DB_HOST` | Render PostgreSQL internal hostname |
| `DB_PORT` | `5432` |
| `USE_S3_STORAGE` | `1` |
| `AWS_STORAGE_BUCKET_NAME` | Your S3-compatible bucket name |
| `AWS_ACCESS_KEY_ID` | Storage access key; keep secret |
| `AWS_SECRET_ACCESS_KEY` | Storage secret key; keep secret |
| `AWS_S3_REGION_NAME` | Bucket region (`auto` for Cloudflare R2) |

For Cloudflare R2, also set `AWS_S3_ENDPOINT_URL` to the account's R2 endpoint and `AWS_S3_CUSTOM_DOMAIN` to the bucket's public hostname. For AWS S3, `AWS_S3_ENDPOINT_URL` is normally not needed. Configure the bucket for public read access because the site's service, staff, gallery, offer and customer avatar images are public. Do not put private documents or sensitive customer data in this image bucket.

Keep all credentials in Render's environment settings—never commit them to the repository or add them to README files. The app uses `SECURE_SSL_REDIRECT` and secure cookies when `DJANGO_DEBUG=0`; it also trusts Render's HTTPS proxy header. After HTTPS is working for your final hostname, you can set `SECURE_HSTS_SECONDS` to `31536000`. Do not enable HSTS before confirming HTTPS works on every hostname you use.

### 3. Configure email

Password-reset email uses Django's console backend by default, which is not useful on a hosted site. Configure an SMTP provider in Render before relying on password resets:

| Variable | Example value |
|---|---|
| `EMAIL_BACKEND` | `django.core.mail.backends.smtp.EmailBackend` |
| `EMAIL_HOST` | Your email provider's SMTP hostname |
| `EMAIL_PORT` | Usually `587` |
| `EMAIL_USE_TLS` | `1` |
| `EMAIL_HOST_USER` | SMTP username |
| `EMAIL_HOST_PASSWORD` | SMTP password or API-generated SMTP credential |
| `DEFAULT_FROM_EMAIL` | A verified sender address |

Use the SMTP values and sender address supplied by your email provider.

### 4. Create the first administrator

After the first successful deploy, open the Render service Shell and run:

```bash
python manage.py createsuperuser
```

Use that account to sign in at `/accounts/login/`. A Django superuser can access the salon-admin panel and `/django-admin/`. Add real services, staff, business hours, policies and consented gallery images before announcing the site.

Do **not** run `python manage.py seed_demo` on a public production database: it adds fictional content and known demo credentials. For a temporary demo deployment only, you can seed a separate database, then change or remove the demo accounts before sharing access.

### 5. Verify the deployment

- Visit the Render URL and check the home, services, offers, gallery and contact pages.
- Sign in with the administrator account and verify image uploads and content edits.
- Test registration, booking, and password reset after SMTP is configured.
- Run `python manage.py check --deploy` in the Render Shell and address any production warnings that apply to your deployment.
- Back up the PostgreSQL database and object-storage bucket. Configure a custom domain and HTTPS in Render when ready.

## Environment variables

| Variable | Purpose |
|---|---|
| `DJANGO_SECRET_KEY`, `DJANGO_DEBUG`, `DJANGO_ALLOWED_HOSTS`, `SECURE_HSTS_SECONDS` | Django security and host configuration; set HSTS only after HTTPS is confirmed |
| `DB_ENGINE`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT` | PostgreSQL connection; omit `DB_ENGINE=postgres` for local SQLite |
| `USE_S3_STORAGE`, `AWS_STORAGE_BUCKET_NAME`, `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_S3_REGION_NAME` | Optional persistent image storage |
| `AWS_S3_ENDPOINT_URL`, `AWS_S3_CUSTOM_DOMAIN` | Optional S3-compatible provider configuration |
| `EMAIL_BACKEND`, `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_USE_TLS`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `DEFAULT_FROM_EMAIL` | Optional SMTP email configuration |

## Tests

```bash
python manage.py test
```
