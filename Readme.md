# Ride Management API

A RESTful API built with **Django REST Framework** for managing ride information, users, and ride events.

The application provides optimized ride listing with related rider, driver, and recent ride event data while minimizing database queries for large-scale datasets.

---

# Features

## Core Features

- Django REST Framework based REST API
- User management
- Ride management
- Ride event tracking
- CRUD operations using ViewSets
- Role-based API access control
- Admin-only endpoint access
- Pagination support
- Filtering support
- Sorting support
- Optimized database querying

---

# Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend language |
| Django | Web framework |
| Django REST Framework | REST API framework |
| PostgreSQL | Database |
| django-filter | Filtering |
| JWT Authentication | API security |

---

# Project Architecture

```
ride_management/

├── config/
│   ├── settings.py
│   ├── urls.py
│   └── pagination.py
│
├── user/
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   ├── permissions.py
│   └── urls.py
│
├── ride/
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   ├── filters.py
│   ├── services.py
│   └── urls.py
│
├── rideevent/
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   └── urls.py
│
├── requirements.txt
├── manage.py
└── README.md
```

---

# Database Design

## User

| Field | Type |
|-|-|
| id_user | Integer PK |
| role | VARCHAR |
| first_name | VARCHAR |
| last_name | VARCHAR |
| email | VARCHAR |
| phone_number | VARCHAR |

Roles:

```
admin
driver
rider
```

---

## Ride

| Field | Type |
|-|-|
| id_ride | Integer PK |
| status | VARCHAR |
| id_rider | FK(User) |
| id_driver | FK(User) |
| pickup_latitude | FLOAT |
| pickup_longitude | FLOAT |
| dropoff_latitude | FLOAT |
| dropoff_longitude | FLOAT |
| pickup_time | DATETIME |

---

## Ride Event

| Field | Type |
|-|-|
| id_ride_event | Integer PK |
| id_ride | FK(Ride) |
| description | VARCHAR |
| created_at | DATETIME |

---

# Installation

## 1. Clone Repository

```bash
pip install djangorestframework
pip install markdown       # Markdown support for the browsable API.
pip install django-filter  # Filtering support
```
Or 
```bash
git clone https://github.com/encode/django-rest-framework

cd ride_management
```

---

## 2. Create Virtual Environment

```bash
python -m venv venv
```

Activate:

### Windows

```bash
venv\Scripts\activate
```

### Linux / Mac

```bash
source venv/bin/activate
```

---

## 3. Install Dependencies

```bash
pip install -r requirements.txt
```

---

## 4. Environment Variables

Create:

```
.env
```

Example:

```env
DEBUG=True

DATABASE_NAME=ride_db
DATABASE_USER=postgres
DATABASE_PASSWORD=password
DATABASE_HOST=localhost
DATABASE_PORT=5432

SECRET_KEY=your-secret-key
```

---

## 5. Database Migration

```bash
python manage.py makemigrations

python manage.py migrate
```

---

## 6. Create Admin User

```bash
python manage.py createsuperuser
```

Set user role:

```python
user.role="admin"
user.save()
```

---

## 7. Run Application

```bash
python manage.py runserver
```

API:

```
http://localhost:8000/api/
```

---

# Authentication

All APIs require authentication.

Only users with:

```
role = admin
```

can access endpoints.

Example:

```
Authorization: Bearer <access_token>
```

---

# API Endpoints

## Authentication

### Login

```
POST /api/auth/login/
```

---

# Users

## List Users

```
GET /api/users/
```

## Create User

```
POST /api/users/
```

## Retrieve User

```
GET /api/users/{id}/
```

## Update User

```
PUT /api/users/{id}/
```

## Delete User

```
DELETE /api/users/{id}/
```

---

# Rides

## List Rides

```
GET /api/rides/
```

Example response:

```json
{
    "id_ride": 1,
    "status": "pickup",

    "rider": {
        "id_user": 10,
        "email": "rider@test.com"
    },

    "driver": {
        "id_user": 20,
        "email": "driver@test.com"
    },

    "todays_ride_events": [
        {
            "description": "Status changed to pickup",
            "created_at": "2026-07-22T10:00:00Z"
        }
    ]
}
```

---

## Create Ride

```
POST /api/rides/
```

Example:

```json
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

## Ride Detail

```
GET /api/rides/{id}/
```

---

## Update Ride

```
PATCH /api/rides/{id}/
```

---

## Delete Ride

```
DELETE /api/rides/{id}/
```

---

# Filtering

## Filter by status

```
GET /api/rides/?status=pickup
```

Example:

```
GET /api/rides/?status=dropoff
```

---

## Filter by rider email

```
GET /api/rides/?rider_email=test@example.com
```

---

# Pagination

Default page size:

```
20
```

Example:

```
GET /api/rides/?page=2
```

Custom size:

```
GET /api/rides/?page_size=50
```

---

# Sorting

## Sort by pickup time

Ascending:

```
GET /api/rides/?ordering=pickup_time
```

Descending:

```
GET /api/rides/?ordering=-pickup_time
```

---

## Sort by pickup distance

Example:

```
GET /api/rides/?lat=14.5995&lng=120.9842&ordering=distance
```

Distance calculation is performed in the database to support large datasets.

---

# Performance Optimization

## Problem

RideEvent table can become very large.

A naive implementation:

```python
for ride in rides:
    ride.ride_events.all()
```

creates N+1 queries.

Example:

```
100 rides

101 database queries
```

---

## Solution

The API uses:

### select_related()

For:

```
Ride
 |
 +-- Rider
 |
 +-- Driver
```

Implementation:

```python
Ride.objects.select_related(
    "id_rider",
    "id_driver"
)
```

This performs SQL JOINs.

---

### Prefetch()

For RideEvents:

```python
Prefetch(
    "ride_events",
    queryset=RideEvent.objects.filter(
        created_at__gte=last_24_hours
    ),
    to_attr="todays_ride_events"
)
```

Only the last 24 hours of events are loaded.

---

## Database Queries

Ride List API executes:

```
Query 1:
Ride + Rider + Driver


Query 2:
Only recent RideEvents
```

Total:

```
2 queries
```

(or 3 including pagination COUNT query)

---

# Database Indexes

Indexes are added for frequently queried fields.

## Ride

```
status
pickup_time
```

## RideEvent

```
(id_ride, created_at)
```

These indexes improve:

- filtering
- sorting
- recent event lookup

---

# Error Handling

The API handles:

## Authentication failure

Response:

```json
{
    "detail": "Authentication credentials were not provided."
}
```

Status:

```
401
```

---

## Permission failure

Non-admin user:

```json
{
    "detail": "Admin access required."
}
```

Status:

```
403
```

---

## Resource not found

```json
{
    "detail": "Not found."
}
```

Status:

```
404
```

---

# Testing

Run tests:

```bash
python manage.py test
```

Tests cover:

- Authentication
- Permissions
- CRUD operations
- Filtering
- Pagination
- Query optimization

---

# SQL Reporting

## Trips longer than 1 hour grouped by month and driver

```sql
SELECT
    DATE_TRUNC('month', pickup_event.created_at) AS month,
    CONCAT(
        driver.first_name,
        ' ',
        driver.last_name
    ) AS driver,
    COUNT(*) AS trip_count

FROM rides ride

JOIN users driver
ON ride.id_driver = driver.id_user

JOIN ride_events pickup_event
ON pickup_event.id_ride = ride.id_ride
AND pickup_event.description =
'Status changed to pickup'

JOIN ride_events dropoff_event
ON dropoff_event.id_ride = ride.id_ride
AND dropoff_event.description =
'Status changed to dropoff'

WHERE
dropoff_event.created_at -
pickup_event.created_at >
INTERVAL '1 hour'

GROUP BY
month,
driver

ORDER BY
month;
```

---

# Design Decisions

## Why ViewSets?

ViewSets provide:

- consistent CRUD operations
- less duplicated code
- easy router integration

---

## Why select_related?

Because rider and driver are ForeignKey relationships.

It avoids additional SQL queries.

---

## Why Prefetch?

RideEvent is a large one-to-many table.

Only recent events are required, so loading all events would hurt performance.

---

## Why calculate distance in database?

Sorting should happen before pagination.

Doing it in Python would require loading the entire dataset into memory.

---

# Future Improvements

Possible production improvements:

- Redis caching
- Async event processing
- PostGIS for geographic distance queries
- Background workers for event processing
- API rate limiting
