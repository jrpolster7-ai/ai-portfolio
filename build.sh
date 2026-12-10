#!/usr/bin/env bash
# Render runs this on every deploy.
# The database is Render Postgres (DATABASE_URL comes from render.yaml).
# seed_portfolio updates the content to match content/portfolio.yaml;
# contact messages and logins are kept.
set -o errexit

pip install -r requirements.txt
python manage.py collectstatic --no-input
python manage.py migrate --no-input
python manage.py seed_portfolio

# Staff login for the /inbox/ page. Set DJANGO_SUPERUSER_USERNAME,
# DJANGO_SUPERUSER_EMAIL and DJANGO_SUPERUSER_PASSWORD in Render's dashboard.
if [ -n "$DJANGO_SUPERUSER_USERNAME" ] && [ -n "$DJANGO_SUPERUSER_PASSWORD" ]; then
  python manage.py createsuperuser --no-input || echo "Superuser already exists."
fi
