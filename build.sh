#!/usr/bin/env bash
# Render runs this on every deploy.
# The SQLite database is rebuilt from scratch each time, so the site content
# always matches content/portfolio.yaml. Contact messages sent through the
# live site are lost on each redeploy or restart (free plan has no disk).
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
