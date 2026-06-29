#!/usr/bin/env bash
# Railway / production release script
set -e
python manage.py migrate --noinput
python manage.py collectstatic --noinput
python manage.py seed_letters
