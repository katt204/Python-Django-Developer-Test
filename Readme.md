# Ride Management API

A RESTful API built with **Django REST Framework** for managing rides, users, and ride events.

The Ride List endpoint returns related rider/driver data and only the last 24 hours of ride events, using `select_related` + filtered `Prefetch` so large `RideEvent` tables stay efficient (~2–3 SQL queries including pagination `COUNT`).

---

## Features

- DRF ViewSet CRUD for **User**, **Ride**, and **RideEvent**
- JWT authentication
- Admin-role-only API access (`role = admin`)
- Ride list pagination
- Filtering by ride `status` and rider email
- Sorting by `pickup_time` and by GPS distance (computed in SQL)
- Optimized `todays_ride_events` prefetch (last 24 hours only)

---

## Tech stack

| Technology | Purpose |
|---|---|
| Python / Django 5.2 | Web framework |
| Django REST Framework | REST API |
| djangorestframework-simplejwt | JWT auth |
| django-filter | Filtering |
| SQLite (default) / PostgreSQL | Database |

---

## Project layout

```
app/                 # Django project settings, URLs, pagination
user/                # User model, auth permission, ViewSet
ride/                # Ride model, filters, distance ordering, ViewSet
rideevent/           # RideEvent model and ViewSet
requirements.txt
manage.py
Readme.md
```

---

## Database design

### User (`users`)

| Field | Type |
|---|---|
| id_user | INT PK |
| role | VARCHAR (`admin`, `rider`, `driver`) |
| first_name | VARCHAR |
| last_name | VARCHAR |
| email | VARCHAR (unique) |
| phone_number | VARCHAR |

Password / auth fields come from Django’s `AbstractBaseUser` (required for JWT login) and are not part of the domain table definition above.

### Ride (`rides`)

| Field | Type |
|---|---|
| id_ride | INT PK |
| status | VARCHAR (`en-route`, `pickup`, `dropoff`) |
| id_rider | FK → User |
| id_driver | FK → User (nullable) |
| pickup_latitude / pickup_longitude | FLOAT |
| dropoff_latitude / dropoff_longitude | FLOAT |
| pickup_time | DATETIME |

### RideEvent (`ride_events`)

| Field | Type |
|---|---|
| id_ride_event | INT PK |
| id_ride | FK → Ride |
| description | VARCHAR |
| created_at | DATETIME |

Indexes: `rides(status)`, `rides(pickup_time)`, `ride_events(id_ride, created_at)`.

---

## Setup

### 1. Clone and virtualenv

```bash
git clone https://github.com/katt204/Python-Django-Developer-Test.git
cd Python-Django-Developer-Test
python -m venv venv
```

Windows:

```bash
venv\Scripts\activate
```

Linux / macOS:

```bash
source venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Environment (optional)

Create a `.env` file:

```env
DEBUG=True
SECRET_KEY=change-me

# Leave DATABASE_NAME unset to use SQLite.
# For PostgreSQL:
# DATABASE_NAME=ride_db
# DATABASE_USER=postgres
# DATABASE_PASSWORD=password
# DATABASE_HOST=localhost
# DATABASE_PORT=5432
```

### 4. Migrate and create an admin user

```bash
python manage.py migrate
python manage.py shell
```

```python
from user.models import User

User.objects.create_superuser(
    email="admin@example.com",
    password="adminpass123",
    first_name="Admin",
    last_name="User",
    phone_number="0000000000",
    role="admin",
)
```

### 5. Run

```bash
python manage.py runserver
```

API root: `http://127.0.0.1:8000/api/`

### 6. Tests

```bash
python manage.py test
```

---

## Authentication

All API endpoints (except login/refresh) require:

1. A valid JWT
2. `role = admin`

### Login

```http
POST /api/auth/login/
Content-Type: application/json

{
  "email": "admin@example.com",
  "password": "adminpass123"
}
```

Response:

```json
{
  "access": "<token>",
  "refresh": "<token>"
}
```

### Authenticated request

```http
Authorization: Bearer <access>
```

Refresh: `POST /api/auth/refresh/` with `{"refresh": "<token>"}`.

Non-admin users receive `403` with `"Admin access required."`

---

## Endpoints

| Method | Path | Description |
|---|---|---|
| POST | `/api/auth/login/` | Obtain JWT |
| POST | `/api/auth/refresh/` | Refresh JWT |
| CRUD | `/api/users/` | Users |
| CRUD | `/api/rides/` | Rides |
| CRUD | `/api/ride-events/` | Ride events |

### Example ride list item

```json
{
  "id_ride": 1,
  "status": "pickup",
  "rider": {
    "id_user": 10,
    "email": "rider@test.com",
    "role": "rider",
    "first_name": "Riley",
    "last_name": "Rider",
    "phone_number": "222"
  },
  "driver": {
    "id_user": 20,
    "email": "driver@test.com",
    "role": "driver",
    "first_name": "Dana",
    "last_name": "Driver",
    "phone_number": "333"
  },
  "pickup_latitude": 14.5995,
  "pickup_longitude": 120.9842,
  "dropoff_latitude": 14.676,
  "dropoff_longitude": 121.0437,
  "pickup_time": "2026-07-22T10:00:00Z",
  "todays_ride_events": [
    {
      "id_ride_event": 1,
      "id_ride": 1,
      "description": "Status changed to pickup",
      "created_at": "2026-07-22T10:00:00Z"
    }
  ]
}
```

Create ride:

```http
POST /api/rides/
Authorization: Bearer <access>

{
  "status": "en-route",
  "id_rider": 10,
  "id_driver": 20,
  "pickup_latitude": 14.5995,
  "pickup_longitude": 120.9842,
  "dropoff_latitude": 14.6760,
  "dropoff_longitude": 121.0437,
  "pickup_time": "2026-07-22T10:00:00Z"
}
```

---

## Filtering

```http
GET /api/rides/?status=pickup
GET /api/rides/?rider_email=rider@test.com
```

---

## Pagination

Default page size: **20**. Use `page` and optional `page_size` (max 100).

```http
GET /api/rides/?page=2
GET /api/rides/?page_size=50
```

---

## Sorting

### By pickup time

```http
GET /api/rides/?ordering=pickup_time
GET /api/rides/?ordering=-pickup_time
```

### By distance to a GPS point

Distance is calculated in the database (Haversine, km) so sorting happens before pagination on large tables.

```http
GET /api/rides/?lat=14.5995&lng=120.9842&ordering=distance
GET /api/rides/?lat=14.5995&lng=120.9842&ordering=-distance
```

`lat` and `lng` are required when ordering by `distance`.

---

## Performance design

### Problem

Naively loading `ride.ride_events.all()` per ride causes N+1 queries and can pull a huge event history.

### Solution

```python
Ride.objects.select_related("id_rider", "id_driver").prefetch_related(
    Prefetch(
        "ride_events",
        queryset=RideEvent.objects.filter(created_at__gte=last_24_hours),
        to_attr="todays_ride_events",
    )
)
```

Typical Ride List SQL:

1. `COUNT(*)` (pagination)
2. Rides + rider + driver (`JOIN`)
3. Recent RideEvents for the page of ride IDs only

JWT authentication may add one user lookup query; that is separate from the list payload queries.

SQLite registers `acos` / `cos` / `sin` / `radians` at connection time so the same distance SQL works locally without PostGIS.

---

## Error handling

| Case | Status | Example |
|---|---|---|
| Missing credentials | 401 | Authentication credentials were not provided. |
| Non-admin user | 403 | Admin access required. |
| Missing lat/lng for distance sort | 400 | Sorting by distance requires numeric 'lat' and 'lng'… |
| Not found | 404 | Not found. |

---

## Bonus SQL report

Trips whose pickup→dropoff duration exceeds 1 hour, grouped by month and driver.

Assumes RideEvents with descriptions `'Status changed to pickup'` and `'Status changed to dropoff'` are already populated.

```sql
SELECT
    DATE_TRUNC('month', pickup_event.created_at) AS month,
    CONCAT(driver.first_name, ' ', driver.last_name) AS driver,
    COUNT(*) AS trip_count
FROM rides AS ride
JOIN users AS driver
    ON ride.id_driver = driver.id_user
JOIN ride_events AS pickup_event
    ON pickup_event.id_ride = ride.id_ride
    AND pickup_event.description = 'Status changed to pickup'
JOIN ride_events AS dropoff_event
    ON dropoff_event.id_ride = ride.id_ride
    AND dropoff_event.description = 'Status changed to dropoff'
WHERE dropoff_event.created_at - pickup_event.created_at > INTERVAL '1 hour'
GROUP BY month, driver
ORDER BY month, driver;
```

This report targets PostgreSQL (`DATE_TRUNC` / `INTERVAL`).

---

## Design decisions

- **Custom `User` as `AUTH_USER_MODEL`** so `role` can enforce admin-only access with JWT.
- **ViewSets** for consistent CRUD and router wiring.
- **`select_related`** for rider/driver (many-to-one).
- **Filtered `Prefetch`** so only last-24h events are loaded.
- **DB-side Haversine distance** so `ORDER BY distance` + `LIMIT` stay efficient; Python-side sorting would break pagination on large tables.
- **Admin permission class** applied on every ViewSet (and as DRF default).

---

## Future improvements

- PostGIS / geography types for distance
- Redis caching for hot ride lists
- Rate limiting
- Async workers for event fan-out
