# PulseNotify API Testing Guide

Quick reference for testing all endpoints using curl or Postman.

## Base URL
```
http://localhost:8000/api
```

## 1. Register a New User

### cURL
```bash
curl -X POST http://localhost:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "alice",
    "password": "securepass123",
    "email": "alice@example.com"
  }'
```

### Expected Response (201)
```json
{
  "username": "alice",
  "email": "alice@example.com",
  "access": "eyJ0eXAiOiJKV1QiLC...",
  "refresh": "eyJ0eXAiOiJKV1QiLC...",
  "role": "user"
}
```

**Save the `access` token for subsequent requests**

---

## 2. Login (Get Tokens)

### cURL
```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "alice",
    "password": "securepass123"
  }'
```

### Expected Response (200)
```json
{
  "username": "alice",
  "email": "alice@example.com",
  "access": "eyJ0eXAiOiJKV1QiLC...",
  "refresh": "eyJ0eXAiOiJKV1QiLC...",
  "role": "user"
}
```

---

## 3. Create a Price Alert

### cURL
```bash
curl -X POST http://localhost:8000/api/alerts/create/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer {ACCESS_TOKEN}" \
  -d '{
    "origin": "DEL",
    "destination": "BOM",
    "threshold_price": "5000.00"
  }'
```

**Replace `{ACCESS_TOKEN}` with the token from step 1 or 2**

### Expected Response (201)
```json
{
  "id": 1,
  "origin": "DEL",
  "destination": "BOM",
  "threshold_price": "5000.00",
  "status": "active",
  "created_at": "2026-05-25T00:05:52.123456Z"
}
```

### Create Multiple Alerts
```bash
# DEL-BOM alert
curl -X POST http://localhost:8000/api/alerts/create/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer {TOKEN}" \
  -d '{"origin": "DEL", "destination": "BOM", "threshold_price": "4500.00"}'

# BLR-HYD alert
curl -X POST http://localhost:8000/api/alerts/create/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer {TOKEN}" \
  -d '{"origin": "BLR", "destination": "HYD", "threshold_price": "2000.00"}'

# DEL-BLR alert
curl -X POST http://localhost:8000/api/alerts/create/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer {TOKEN}" \
  -d '{"origin": "DEL", "destination": "BLR", "threshold_price": "6000.00"}'
```

---

## 4. List Your Alerts

### cURL
```bash
curl -X GET http://localhost:8000/api/alerts/ \
  -H "Authorization: Bearer {ACCESS_TOKEN}"
```

### Expected Response (200)
```json
[
  {
    "id": 1,
    "origin": "DEL",
    "destination": "BOM",
    "threshold_price": "5000.00",
    "status": "active",
    "created_at": "2026-05-25T00:05:52.123456Z"
  }
]
```

---

## 5. Check Mock Flight Price

### cURL
```bash
# DEL-BOM route
curl http://localhost:8000/api/flights/price/?route=DEL-BOM

# BLR-HYD route
curl http://localhost:8000/api/flights/price/?route=BLR-HYD

# DEL-BLR route
curl http://localhost:8000/api/flights/price/?route=DEL-BLR

# BOM-GOA route
curl http://localhost:8000/api/flights/price/?route=BOM-GOA
```

### Expected Response (200)
```json
{
  "route": "DEL-BOM",
  "price": 4200
}
```

**Note:** Price is random each time within the range. Call multiple times to see different values.

---

## 6. Deactivate an Alert

### cURL
```bash
curl -X DELETE http://localhost:8000/api/alerts/1/ \
  -H "Authorization: Bearer {ACCESS_TOKEN}"
```

### Expected Response (200)
```json
{
  "status": "inactive"
}
```

**The alert is now deactivated and won't be checked by Celery.**

---

## 7. Admin Summary (System Statistics)

### First, create an admin user or promote existing user to admin

**Via Django shell:**
```bash
python manage.py shell
```

```python
from django.contrib.auth.models import User
from pulse.models import UserProfile

# Option 1: Create new admin user
admin = User.objects.create_user(username='admin', password='admin123')
admin.profile.role = UserProfile.Role.ADMIN
admin.profile.save()

# Option 2: Promote existing user
alice = User.objects.get(username='alice')
alice.profile.role = UserProfile.Role.ADMIN
alice.profile.save()

exit()
```

### Login as Admin

```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "admin",
    "password": "admin123"
  }'
```

**Copy the `access` token from response**

### Get Admin Summary

```bash
curl -X GET http://localhost:8000/api/admin/summary/ \
  -H "Authorization: Bearer {ADMIN_TOKEN}"
```

### Expected Response (200)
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

### Regular User Trying Admin Endpoint (Should Fail)

```bash
curl -X GET http://localhost:8000/api/admin/summary/ \
  -H "Authorization: Bearer {USER_TOKEN}"
```

### Expected Response (403)
```json
{
  "detail": "You do not have permission to perform this action."
}
```

---

## Testing Workflow

### Scenario 1: Create Alert and Check Price

```bash
# 1. Register user
TOKEN=$(curl -s -X POST http://localhost:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "bob",
    "password": "pass123",
    "email": "bob@example.com"
  }' | jq -r '.access')

# 2. Create alert for DEL-BOM with threshold ₹5000
curl -X POST http://localhost:8000/api/alerts/create/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "origin": "DEL",
    "destination": "BOM",
    "threshold_price": "5000.00"
  }'

# 3. Check current price (repeat to see variation)
curl http://localhost:8000/api/flights/price/?route=DEL-BOM
curl http://localhost:8000/api/flights/price/?route=DEL-BOM
curl http://localhost:8000/api/flights/price/?route=DEL-BOM

# 4. List alerts
curl -H "Authorization: Bearer $TOKEN" \
  http://localhost:8000/api/alerts/

# 5. Deactivate alert (if price doesn't trigger, manually deactivate)
curl -X DELETE http://localhost:8000/api/alerts/1/ \
  -H "Authorization: Bearer $TOKEN"
```

---

## Error Testing

### Test Invalid Username/Password

```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "wronguser",
    "password": "wrongpass"
  }'
```

**Expected (401):**
```json
{
  "error": "Invalid credentials"
}
```

### Test Missing Required Fields

```bash
curl -X POST http://localhost:8000/api/alerts/create/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer {TOKEN}" \
  -d '{
    "origin": "DEL"
  }'
```

**Expected (400):**
```json
{
  "destination": ["This field is required."],
  "threshold_price": ["This field is required."]
}
```

### Test Accessing Protected Endpoint Without Token

```bash
curl -X GET http://localhost:8000/api/alerts/
```

**Expected (401):**
```json
{
  "detail": "Authentication credentials were not provided."
}
```

### Test Accessing Non-Existent Alert

```bash
curl -X DELETE http://localhost:8000/api/alerts/999/ \
  -H "Authorization: Bearer {TOKEN}"
```

**Expected (404):**
```json
{
  "error": "Not found"
}
```

### Test Non-Existent Route

```bash
curl http://localhost:8000/api/flights/price/?route=ABC-XYZ
```

**Expected (404):**
```json
{
  "error": "Route not found"
}
```

---

## Postman Collection

You can import this as a Postman collection (save as `PulseNotify.postman_collection.json`):

```json
{
  "info": {
    "name": "PulseNotify API",
    "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"
  },
  "item": [
    {
      "name": "Register User",
      "request": {
        "method": "POST",
        "url": "{{base_url}}/auth/register/",
        "header": [{"key": "Content-Type", "value": "application/json"}],
        "body": {
          "mode": "raw",
          "raw": "{\"username\": \"alice\", \"password\": \"pass123\", \"email\": \"alice@example.com\"}"
        }
      }
    },
    {
      "name": "Login",
      "request": {
        "method": "POST",
        "url": "{{base_url}}/auth/login/",
        "header": [{"key": "Content-Type", "value": "application/json"}],
        "body": {
          "mode": "raw",
          "raw": "{\"username\": \"alice\", \"password\": \"pass123\"}"
        }
      }
    },
    {
      "name": "Create Alert",
      "request": {
        "method": "POST",
        "url": "{{base_url}}/alerts/create/",
        "header": [
          {"key": "Content-Type", "value": "application/json"},
          {"key": "Authorization", "value": "Bearer {{token}}"}
        ],
        "body": {
          "mode": "raw",
          "raw": "{\"origin\": \"DEL\", \"destination\": \"BOM\", \"threshold_price\": \"5000.00\"}"
        }
      }
    },
    {
      "name": "List Alerts",
      "request": {
        "method": "GET",
        "url": "{{base_url}}/alerts/",
        "header": [{"key": "Authorization", "value": "Bearer {{token}}"}]
      }
    },
    {
      "name": "Get Price",
      "request": {
        "method": "GET",
        "url": "{{base_url}}/flights/price/?route=DEL-BOM"
      }
    },
    {
      "name": "Admin Summary",
      "request": {
        "method": "GET",
        "url": "{{base_url}}/admin/summary/",
        "header": [{"key": "Authorization", "value": "Bearer {{admin_token}}"}]
      }
    }
  ],
  "variable": [
    {"key": "base_url", "value": "http://localhost:8000/api"},
    {"key": "token", "value": ""},
    {"key": "admin_token", "value": ""}
  ]
}
```

---

## Testing with Python Requests

```python
import requests

BASE_URL = "http://localhost:8000/api"

# Register
resp = requests.post(f"{BASE_URL}/auth/register/", json={
    "username": "alice",
    "password": "pass123",
    "email": "alice@example.com"
})
token = resp.json()['access']

# Create alert
resp = requests.post(
    f"{BASE_URL}/alerts/create/",
    headers={"Authorization": f"Bearer {token}"},
    json={
        "origin": "DEL",
        "destination": "BOM",
        "threshold_price": "5000.00"
    }
)
print(resp.json())

# List alerts
resp = requests.get(
    f"{BASE_URL}/alerts/",
    headers={"Authorization": f"Bearer {token}"}
)
print(resp.json())

# Get price
resp = requests.get(f"{BASE_URL}/flights/price/?route=DEL-BOM")
print(resp.json())
```

---

## Notes

- **JWT Tokens**: Access tokens expire after 24 hours (configurable in `.env`)
- **Random Prices**: Mock endpoint returns random prices in range per route
- **Celery Tasks**: Require separate celery worker and beat processes running
- **Admin Status**: Only users with `role='admin'` can access `/api/admin/summary/`
- **Alert Ownership**: Users only see their own alerts via `/api/alerts/`
