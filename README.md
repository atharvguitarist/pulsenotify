# PulseNotify - Flight Price Monitor & Alert System

PulseNotify is a Django + DRF backend assignment that lets users create flight price alerts. Celery Beat checks active routes every 60 seconds, calls the internal mock flight price endpoint, and triggers an asynchronous notification task whenever the current price is less than or equal to the user's threshold.

## Tech stack

- Django 5
- Django REST Framework
- SimpleJWT
- PostgreSQL
- Redis
- Celery + Celery Beat
- requests
- Docker Compose

## Project structure

```text
pulsenotify_assignment/
├── docker-compose.yml
├── manage.py
├── requirements.txt
├── .env.example
├── pulsenotify/
│   ├── celery.py
│   ├── urls.py
│   └── settings/
│       ├── base.py
│       ├── local.py
│       └── production.py
├── pulse/
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   ├── urls.py
│   ├── tasks.py
│   ├── signals.py
│   ├── permissions.py
│   └── tests.py
└── postman/
    └── PulseNotify.postman_collection.json
```

## Setup

### 1. Create virtual environment

```bash
python -m venv .venv
```

Windows PowerShell:

```bash
.venv\Scripts\Activate.ps1
```

macOS/Linux:

```bash
source .venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Create `.env`

```bash
cp .env.example .env
```

For Windows, copy `.env.example` manually and rename the copy to `.env`.

### 4. Start PostgreSQL and Redis

```bash
docker compose up -d
```

### 5. Run migrations

```bash
python manage.py migrate
```

### 6. Create admin/superuser

```bash
python manage.py createsuperuser
```

To make any normal API user an assignment admin, open Django shell:

```bash
python manage.py shell
```

```python
from django.contrib.auth.models import User
from pulse.models import UserProfile
u = User.objects.get(username='alice')
u.profile.role = UserProfile.Role.ADMIN
u.profile.save()
```

## Run the project

You need three terminals.

### Terminal 1 - Django server

```bash
python manage.py runserver
```

### Terminal 2 - Celery worker

```bash
celery -A pulsenotify worker --loglevel=info
```

### Terminal 3 - Celery Beat

```bash
celery -A pulsenotify beat --loglevel=info
```

Celery Beat fires `check_prices` every 60 seconds. The worker receives `send_notification` when an alert threshold is met.

## API endpoints

Base URL: `http://localhost:8000`

| Method | Endpoint | Auth | Purpose |
|---|---|---|---|
| POST | `/api/auth/register/` | Public | Register user and return JWT |
| POST | `/api/auth/login/` | Public | Login and return JWT |
| POST | `/api/alerts/` | JWT | Create a price alert |
| GET | `/api/alerts/` | JWT | Fetch logged-in user's alerts only |
| DELETE | `/api/alerts/<id>/` | JWT | Mark alert inactive |
| GET | `/api/flights/price/?route=DEL-BOM` | Public | Mock internal flight price feed |
| GET | `/api/admin/summary/` | Admin JWT | Platform-wide alert/notification stats |

## Example requests

### Register

```bash
curl -X POST http://localhost:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{"username":"alice","password":"securepass","email":"alice@example.com"}'
```

### Login

```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username":"alice","password":"securepass"}'
```

### Create alert

```bash
curl -X POST http://localhost:8000/api/alerts/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{"origin":"DEL","destination":"BOM","threshold_price":"4500.00"}'
```

### Fetch alerts

```bash
curl http://localhost:8000/api/alerts/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Mock price feed

```bash
curl "http://localhost:8000/api/flights/price/?route=DEL-BOM"
```

### Admin summary

```bash
curl http://localhost:8000/api/admin/summary/ \
  -H "Authorization: Bearer ADMIN_ACCESS_TOKEN"
```

## Run tests

```bash
python manage.py test
```

The tests cover:

1. Threshold comparison logic.
2. NotificationLog creation and async notification behavior.
3. User alert scoping.
4. UserProfile signal creation.

## Postman collection

Import this file into Postman:

```text
postman/PulseNotify.postman_collection.json
```

The collection includes 13 named scenarios covering auth, alerts, mock price feed, admin access, and error cases.

## Notes for submission

- Do not commit `.env`.
- Commit `.env.example`.
- Commit `requirements.txt`.
- Ensure Docker Compose services are running before migrations.
- Keep server, worker, and beat running together while testing background jobs.
