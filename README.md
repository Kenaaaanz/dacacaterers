# Daca Caterers

A Django website for Daca Caterers, with a public-facing editorial site and an authenticated content-management area.

## Run locally

1. Create and activate a Python virtual environment.
2. Install dependencies with `pip install -r requirements.txt`.
3. Copy `.env.example` to `.env` and set a private `SECRET_KEY`.
4. Run `python manage.py migrate`.
5. Run `python manage.py createsuperuser`.
6. Start the website with `python manage.py runserver`.

The public website is at `http://127.0.0.1:8000/`. Sign in to `/admin/` with the superuser account to see the Daca-branded Django Unfold dashboard and manage site settings, page content, services, photos, journal posts, inquiries, and booking requests. The dashboard includes six live activity charts and operational status cards.

## Email and media

Without SMTP credentials, Django prints notification messages to the development console. Set the `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `EMAIL_USE_TLS`, `DEFAULT_FROM_EMAIL`, and `MANAGER_EMAIL` environment variables to deliver mail. Inquiry replies are written by an administrator and sent using the **Send selected inquiry replies** admin action.

Inquiry and booking forms show examples for each field and accept event dates in `YYYY-MM-DD` format.

To store uploaded photographs and other media on Cloudinary, set `CLOUDINARY_CLOUD_NAME`, `CLOUDINARY_API_KEY`, and `CLOUDINARY_API_SECRET` in the private `.env` file using the values from the Cloudinary Console API Keys page. When all three are configured, Django automatically uses Cloudinary media storage and serves media through Cloudinary's CDN. If none are set, local development continues using `media/`; a partial configuration is rejected with a clear startup error. Never commit the populated `.env` file or expose the API secret.

### Render deployment

Render must collect static assets during each build so WhiteNoise can serve the site and admin stylesheets. Set the Render build command to:

```text
pip install -r requirements.txt && python manage.py collectstatic --no-input
```

Use `gunicorn daca_site.wsgi:application` as the start command, and run `python manage.py migrate` as a separate pre-deploy step. After deploying, check that `/static/css/site.css` and `/static/css/admin.css` both return HTTP 200.

For production, configure durable media storage, HTTPS, a production database, secure environment variables, and `DEBUG=False`. The site starts with the supplied company contact details: `dmgichaba@yahoo.com`, `+254725828040`, `+254710728721`, and Solar Plaza, 1st Floor, Suite 10, Daraja Mbili Market, along Kisii–Kisumu Road. The phone numbers, WhatsApp number, email, address, Instagram URL, and homepage copy can be updated under **Site settings** in the admin.
