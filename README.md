# Brianna's Mailbox ❤️

A magical digital love mailbox from **Aaric** to **Brianna**. Built with Django, SQLite (dev), and a cozy 8-bit pixel art frontend.

Brianna visits the site, clicks the mailbox, and receives a random love letter. Aaric manages letters through a secure admin panel.

## Features

- **Pixel art mailbox scene** — house, trees, flowers, animated clouds, stars, and falling petals
- **Interactive mailbox** — door opens, flag raises for new mail, 8-bit sound effects
- **Random love letters** — weighted by category, never the same letter twice in a row
- **Letter categories** — Normal, Rare, Anniversary, Birthday, Special Surprise (coupons)
- **Memory Book** — browse all previously discovered letters with favorites
- **Admin panel** — Aaric can add, edit, and delete letters with a live dashboard
- **Background music toggle** — gentle 8-bit melody
- **PostgreSQL-ready** — swap `DATABASE_URL` for Railway deployment

## Quick Start

### 1. Clone and install

```bash
git clone <repo-url>
cd briannas-mailbox
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure environment

```bash
cp .env.example .env
# Edit .env — set SECRET_KEY and ADMIN_PASSWORD
```

### 3. Migrate and seed

```bash
python manage.py migrate
python manage.py seed_letters
```

This creates the admin user and sample love letters (including surprise coupons).

### 4. Run the dev server

```bash
python manage.py runserver
```

- **Mailbox:** http://127.0.0.1:8000/
- **Admin panel:** http://127.0.0.1:8000/admin-panel/
- **Django admin:** http://127.0.0.1:8000/django-admin/

Default admin credentials (change in `.env`):

| Field    | Default        |
|----------|----------------|
| Username | `aaric`        |
| Password | `lovebrianna`  |

## API Endpoints

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/api/mailbox/status/` | Public | Flag state and unread count |
| POST | `/api/mailbox/open/` | Public | Open mailbox, get random letter |
| POST | `/api/letters/<id>/favorite/` | Public | Toggle favorite heart |
| GET | `/api/memory-book/` | Public | All discovered letters |
| POST | `/api/admin/login/` | Public | Admin login |
| POST | `/api/admin/logout/` | Admin | Logout |
| GET | `/api/admin/me/` | Admin | Check session |
| GET | `/api/admin/dashboard/` | Admin | Dashboard stats |
| GET/POST | `/api/admin/letters/` | Admin | List / create letters |
| GET/PUT/DELETE | `/api/admin/letters/<id>/` | Admin | Read / update / delete |

## Database Model

```
LoveLetter
├── id
├── title
├── content
├── date_written
├── category (normal | rare | anniversary | birthday | special_surprise)
├── is_rare
├── created_at
└── updated_at
```

## Deploying to Railway

1. Set environment variables:
   - `SECRET_KEY` — random secret string
   - `DEBUG=False`
   - `ALLOWED_HOSTS=your-app.railway.app`
   - `DATABASE_URL` — Railway PostgreSQL connection string
   - `ADMIN_USERNAME` / `ADMIN_PASSWORD`
   - `CSRF_TRUSTED_ORIGINS=https://your-app.railway.app`

2. Railway will run `release.sh` (migrate, collectstatic, seed).

3. Start command (Procfile): `gunicorn config.wsgi`

## Project Structure

```
briannas-mailbox/
├── config/              # Django settings & URLs
├── letters/             # Main app (models, API, services)
│   └── management/
│       └── commands/
│           └── seed_letters.py
├── static/
│   ├── css/             # Pixel art styles
│   └── js/              # Mailbox, admin, sounds
├── templates/
│   ├── index.html       # Brianna's mailbox
│   └── admin_panel.html # Aaric's admin
├── requirements.txt
├── Procfile
└── release.sh
```

## Made with love

Every letter is a little piece of Aaric's heart, waiting in the mailbox for Brianna. ❤️
