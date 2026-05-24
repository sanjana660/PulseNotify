# PulseNotify - Flight Price Monitor & Alert System

A Django REST API backend for monitoring flight prices and sending real-time alerts when prices drop below user-specified thresholds.

## Features

- **User Authentication**: JWT-based authentication with user profiles
- **Price Alerts**: Create, list, and manage flight price alerts
- **Async Notifications**: Celery-based asynchronous notification system
- **Scheduled Price Checking**: Celery Beat for automatic price monitoring every 60 seconds
- **Admin Dashboard**: System-wide statistics and analytics
- **Mock Price Feed**: Internal endpoint simulating flight price API

## Project Structure

```
PulseNotify/
├── pulsenotify/              # Project settings and configuration
│   ├── settings/
│   │   ├── base.py          # Shared configuration
│   │   ├── local.py         # Local development settings
│   │   └── production.py    # Production settings
│   ├── celery.py            # Celery app configuration
│   ├── urls.py              # Root URL configuration
│   └── wsgi.py
├── pulse/                    # Main Django app
│   ├── models.py            # Database models
│   ├── views.py             # API views
│   ├── serializers.py       # DRF serializers
│   ├── permissions.py       # Custom permissions
│   ├── tasks.py             # Celery tasks
│   ├── tests.py             # Unit tests
│   ├── urls.py              # App URL routing
│   └── migrations/
├── manage.py
├── requirements.txt
├── docker-compose.yml       # PostgreSQL + Redis + PgAdmin
└── .env                     # Environment variables
```

## Installation

### Prerequisites
- Python 3.10+
- pip/virtualenv

### Setup

1. **Clone and navigate to project:**
```bash
cd c:\Users\User\Airtribe\PulseNotify
```

2. **Create virtual environment (already done):**
```bash
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

4. **Run migrations:**
```bash
python manage.py migrate
```

5. **Create superuser:**
```bash
python manage.py createsuperuser
```

6. **Set admin role:**
```bash
python manage.py shell
>>> from django.contrib.auth.models import User
>>> from pulse.models import UserProfile
>>> u = User.objects.get(username='admin')
>>> u.profile.role = UserProfile.Role.ADMIN
>>> u.profile.save()
```

## Running the Application

### Development Server

**Terminal 1 - Django Dev Server:**
```bash
python manage.py runserver
```
Server runs at `http://localhost:8000`

### With Celery (Optional - requires Redis)

When Docker and Redis are available:

**Terminal 1 - Django Dev Server:**
```bash
python manage.py runserver
```

**Terminal 2 - Celery Worker:**
```bash
celery -A pulsenotify worker --loglevel=info
```

**Terminal 3 - Celery Beat (Scheduler):**
```bash
celery -A pulsenotify beat --loglevel=info
```

## API Endpoints

### Authentication

#### Register User
```http
POST /api/auth/register/
Content-Type: application/json

{
  "username": "alice",
  "password": "securepass123",
  "email": "alice@example.com"
}
```

**Response (201):**
```json
{
  "username": "alice",
  "email": "alice@example.com",
  "access": "eyJ0eXAiOiJKV1QiLC...",
  "refresh": "eyJ0eXAiOiJKV1QiLC...",
  "role": "user"
}
```

#### Login
```http
POST /api/auth/login/
Content-Type: application/json

{
  "username": "alice",
  "password": "securepass123"
}
```

**Response (200):**
```json
{
  "username": "alice",
  "email": "alice@example.com",
  "access": "eyJ0eXAiOiJKV1QiLC...",
  "refresh": "eyJ0eXAiOiJKV1QiLC...",
  "role": "user"
}
```

### Price Alerts

#### Create Alert
```http
POST /api/alerts/create/
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "origin": "DEL",
  "destination": "BOM",
  "threshold_price": "4500.00"
}
```

**Response (201):**
```json
{
  "id": 1,
  "origin": "DEL",
  "destination": "BOM",
  "threshold_price": "4500.00",
  "status": "active",
  "created_at": "2026-05-25T00:05:52.123456Z"
}
```

#### List Alerts
```http
GET /api/alerts/
Authorization: Bearer {access_token}
```

**Response (200):**
```json
[
  {
    "id": 1,
    "origin": "DEL",
    "destination": "BOM",
    "threshold_price": "4500.00",
    "status": "active",
    "created_at": "2026-05-25T00:05:52.123456Z"
  }
]
```

#### Deactivate Alert
```http
DELETE /api/alerts/{id}/
Authorization: Bearer {access_token}
```

**Response (200):**
```json
{
  "status": "inactive"
}
```

### Mock Price Feed

#### Get Flight Price
```http
GET /api/flights/price/?route=DEL-BOM
```

**Response (200):**
```json
{
  "route": "DEL-BOM",
  "price": 4200
}
```

**Available routes:**
- `DEL-BOM` (₹3000-₹7000)
- `BLR-HYD` (₹1500-₹4000)
- `DEL-BLR` (₹4000-₹9000)
- `BOM-GOA` (₹2000-₹5000)

### Admin Summary

#### Get System Statistics
```http
GET /api/admin/summary/
Authorization: Bearer {admin_token}
```

**Response (200):**
```json
{
  "total_alerts": 5,
  "active_alerts": 3,
  "triggered_alerts": 2,
  "total_notifications": 4,
  "top_routes": [
    {
      "route": "DEL-BOM",
      "alert_count": 2
    },
    {
      "route": "BLR-HYD",
      "alert_count": 1
    }
  ]
}
```

*Note: Only accessible to users with admin role (403 Forbidden for regular users)*

## Data Models

### UserProfile
```python
class Role(TextChoices):
    ADMIN = 'admin'
    USER = 'user'

user           → OneToOneField(User)
role           → CharField(choices=Role)
created_at     → DateTimeField(auto_now_add=True)
```

### PriceAlert
```python
class Status(TextChoices):
    ACTIVE = 'active'
    INACTIVE = 'inactive'
    TRIGGERED = 'triggered'

user              → ForeignKey(User)
origin            → CharField(max_length=10)
destination       → CharField(max_length=10)
threshold_price   → DecimalField
status            → CharField(choices=Status)
created_at        → DateTimeField(auto_now_add=True)
```

### NotificationLog
```python
alert              → ForeignKey(PriceAlert)
triggered_price    → DecimalField
message            → TextField
notified_at        → DateTimeField(auto_now_add=True)
```

## Testing

Run the test suite:
```bash
python manage.py test
```

**Test Coverage:**
- `PriceThresholdTest`: Price comparison logic (3 tests)
- `NotificationLogTest`: Notification creation (2 tests)
- `AlertScopingTest`: User-scoped alert access (3 tests)
- `UserProfileSignalTest`: Auto-creation of profiles (2 tests)

All tests should pass: **10/10 ✅**

## Environment Configuration

The `.env` file contains:

```env
SECRET_KEY=...
DEBUG=True
DJANGO_SETTINGS_MODULE=pulsenotify.settings.local

DB_ENGINE=django.db.backends.sqlite3
DB_NAME=db.sqlite3

CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0

JWT_ALGORITHM=HS256
JWT_EXPIRATION_HOURS=24

ALLOWED_HOSTS=localhost,127.0.0.1
```

### Switching to PostgreSQL

To use PostgreSQL with Docker:

1. **Update `pulsenotify/settings/local.py`:**
   Uncomment the PostgreSQL database configuration

2. **Start Docker services:**
   ```bash
   docker-compose up -d
   ```

3. **Run migrations:**
   ```bash
   python manage.py migrate
   ```

4. **Access PgAdmin:**
   - URL: `http://localhost:5050`
   - Email: `admin@pulsenotify.local`
   - Password: `admin123`

## Database Schema

**SQLite** (development, default):
- `db.sqlite3` file in project root

**PostgreSQL** (production):
- Requires Docker with `docker-compose up`
- User: `pulsenotify`
- Password: `pulsenotify123`
- Database: `pulsenotify`
- Port: `5432`

## Celery Tasks

### check_prices (Scheduled - every 60 seconds)
- Fetches current prices for all active alert routes
- Compares against user thresholds
- Triggers `send_notification` tasks when thresholds are met

### send_notification (Async)
- Called by `check_prices` via `.delay()`
- Creates `NotificationLog` entry
- Marks alert as `TRIGGERED`
- Non-blocking to avoid blocking the Beat scheduler

## Common Workflows

### Create an Alert and Wait for Notification

1. **Register a user:**
   ```bash
   POST /api/auth/register/
   ```

2. **Create price alert:**
   ```bash
   POST /api/alerts/create/
   { "origin": "DEL", "destination": "BOM", "threshold_price": "5000" }
   ```

3. **Check current price:**
   ```bash
   GET /api/flights/price/?route=DEL-BOM
   ```

4. **If price ≤ threshold:**
   - Celery task fires `send_notification` (with Celery running)
   - `NotificationLog` is created
   - Alert status becomes `TRIGGERED`

5. **List notifications:**
   - Check admin summary or query database

## Error Responses

### 400 Bad Request
```json
{
  "field": ["error message"]
}
```

### 401 Unauthorized
```json
{
  "error": "Invalid credentials"
}
```

### 403 Forbidden
```json
{
  "detail": "You do not have permission to perform this action."
}
```

### 404 Not Found
```json
{
  "error": "Not found"
}
```

## Troubleshooting

### "No module named 'pulse.tasks'"
- Ensure `pulse` app is in `INSTALLED_APPS` in settings
- Celery autodiscovery happens when Django app loads

### "Connection refused" for Redis/PostgreSQL
- Docker not running: Use SQLite for development (default)
- Port already in use: Change port in docker-compose.yml or .env

### JWT Token Expired
- Request new token via `/api/auth/login/`
- Use refresh token to get new access token

### Admin endpoints returning 403
- Ensure user's `profile.role` is set to `UserProfile.Role.ADMIN`
- Check via Django shell or admin panel

## Production Deployment

1. **Set environment variables:**
   ```env
   DEBUG=False
   DJANGO_SETTINGS_MODULE=pulsenotify.settings.production
   SECRET_KEY=<generate-new-key>
   ```

2. **Use PostgreSQL:**
   - Configure database credentials in `.env`
   - Run migrations: `python manage.py migrate`

3. **Collect static files:**
   ```bash
   python manage.py collectstatic
   ```

4. **Run with production WSGI:**
   ```bash
   gunicorn pulsenotify.wsgi:application
   ```

5. **Run Celery with Supervisor/systemd**

## API Summary Table

| Method | Endpoint | Auth | Purpose |
|--------|----------|------|---------|
| POST | `/api/auth/register/` | ❌ | Create new user |
| POST | `/api/auth/login/` | ❌ | Get JWT tokens |
| POST | `/api/alerts/create/` | ✅ | Create price alert |
| GET | `/api/alerts/` | ✅ | List user's alerts |
| DELETE | `/api/alerts/<id>/` | ✅ | Deactivate alert |
| GET | `/api/flights/price/` | ❌ | Get mock price |
| GET | `/api/admin/summary/` | ✅ (ADMIN) | System statistics |

## Technologies Used

- **Django 4.2.13** - Web framework
- **Django REST Framework 3.14.0** - API development
- **SimpleJWT 5.3.1** - JWT authentication
- **Celery 5.3.4** - Async task queue
- **Redis 5.0.1** - Message broker & cache
- **PostgreSQL 15** - Production database
- **SQLite 3** - Development database
- **Psycopg 3.3.4** - PostgreSQL driver

## License

Internal project for Airtribe

## Support

For issues or questions, refer to the technical requirements document or contact the development team.
