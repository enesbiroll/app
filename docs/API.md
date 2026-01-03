# API Reference

## Base URL

```
http://your-server-ip:8000/api
```

## Authentication

All API endpoints (except `/auth/login`) require JWT authentication.

**Header Format:**
```
Authorization: Bearer <your-jwt-token>
```

---

## Authentication Endpoints

### POST /auth/login

Authenticate and receive JWT token.

**Request:**
```json
{
  "email": "admin@admin.com",
  "password": "Admin@12345"
}
```

**Response:**
```json
{
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "user": {
    "id": 1,
    "email": "admin@admin.com",
    "full_name": "Super Administrator",
    "role": "super_admin",
    "company_id": 1
  }
}
```

### GET /auth/me

Get current user information.

**Response:**
```json
{
  "id": 1,
  "email": "admin@admin.com",
  "full_name": "Super Administrator",
  "role": "super_admin",
  "company_id": 1,
  "status": "active"
}
```

---

## Companies Endpoints

### GET /companies

List all companies (super_admin only).

**Response:**
```json
[
  {
    "id": 1,
    "name": "Acme Corporation",
    "slug": "acme",
    "contact_email": "contact@acme.com",
    "contact_phone": "+1234567890",
    "address": "123 Main St",
    "status": "active",
    "max_hotspot_users": 100,
    "max_devices": 500,
    "created_at": "2025-01-01T00:00:00"
  }
]
```

### POST /companies

Create new company (super_admin only).

**Request:**
```json
{
  "name": "New Company",
  "slug": "new-company",
  "contact_email": "contact@newcompany.com",
  "contact_phone": "+1234567890",
  "address": "456 Oak Ave",
  "max_hotspot_users": 200,
  "max_devices": 1000
}
```

---

## Hotspot Users Endpoints

### GET /hotspot-users

List hotspot users for current company.

**Response:**
```json
[
  {
    "id": 1,
    "company_id": 1,
    "username": "john_doe",
    "full_name": "John Doe",
    "email": "john@example.com",
    "phone": "+1234567890",
    "linked_mac_address": "AA:BB:CC:DD:EE:FF",
    "max_sessions": 1,
    "simultaneous_use": 1,
    "valid_from": null,
    "valid_until": "2025-12-31T23:59:59",
    "bandwidth_limit": "2M/2M",
    "status": "active",
    "created_at": "2025-01-01T00:00:00"
  }
]
```

### POST /hotspot-users

Create new hotspot user.

**Request:**
```json
{
  "username": "john_doe",
  "password": "SecurePass123",
  "full_name": "John Doe",
  "email": "john@example.com",
  "phone": "+1234567890",
  "linked_mac_address": "AA:BB:CC:DD:EE:FF",
  "max_sessions": 1,
  "simultaneous_use": 1,
  "valid_from": "2025-01-01T00:00:00",
  "valid_until": "2025-12-31T23:59:59",
  "bandwidth_limit": "2M/2M"
}
```

**Notes:**
- `username` must be unique per company
- `password` will be hashed using bcrypt
- `linked_mac_address` format: AA:BB:CC:DD:EE:FF
- `bandwidth_limit` format: upload/download (e.g., "2M/2M")

### PATCH /hotspot-users/{user_id}

Update hotspot user.

**Request:**
```json
{
  "password": "NewPassword123",
  "status": "suspended",
  "max_sessions": 2
}
```

**Note:** Only provided fields will be updated.

### DELETE /hotspot-users/{user_id}

Delete hotspot user.

**Response:** 204 No Content

---

## Devices Endpoints

### GET /devices

List authorized devices.

**Response:**
```json
[
  {
    "id": 1,
    "company_id": 1,
    "mac_address": "AA:BB:CC:DD:EE:FF",
    "device_name": "iPhone 14",
    "device_type": "smartphone",
    "owner_name": "Jane Smith",
    "owner_email": "jane@example.com",
    "authorization_type": "permanent",
    "status": "authorized",
    "valid_from": null,
    "valid_until": null,
    "notes": "CEO device",
    "created_at": "2025-01-01T00:00:00"
  }
]
```

### POST /devices

Authorize new device (MAC).

**Request:**
```json
{
  "mac_address": "AA:BB:CC:DD:EE:FF",
  "device_name": "MacBook Pro",
  "device_type": "laptop",
  "owner_name": "John Doe",
  "owner_email": "john@example.com",
  "authorization_type": "permanent",
  "notes": "Work laptop"
}
```

---

## Firewalls (NAS) Endpoints

### GET /firewalls

List registered firewalls.

**Response:**
```json
[
  {
    "id": 1,
    "company_id": 1,
    "nas_identifier": "mikrotik-01",
    "nas_ip_address": "192.168.1.1",
    "nas_type": "mikrotik",
    "nas_secret": "XyzAbc123...",
    "location": "Building A",
    "description": "Main entrance hotspot",
    "api_key": "sk_...",
    "status": "active",
    "last_seen_at": "2025-01-15T12:30:00",
    "created_at": "2025-01-01T00:00:00"
  }
]
```

### POST /firewalls

Register new firewall.

**Request:**
```json
{
  "nas_identifier": "pfsense-01",
  "nas_ip_address": "10.0.0.1",
  "nas_type": "pfsense",
  "location": "Data Center",
  "description": "Main gateway"
}
```

**Response:**
Returns firewall object with auto-generated `nas_secret` and `api_key`.

---

## Sessions Endpoints

### GET /sessions

List RADIUS sessions.

**Query Parameters:**
- `active_only` (boolean, default: true) - Show only active sessions

**Response:**
```json
[
  {
    "id": 1,
    "session_id": "abc123def456",
    "company_id": 1,
    "username": "john_doe",
    "mac_address": "AA:BB:CC:DD:EE:FF",
    "ip_address": "192.168.1.100",
    "nas_identifier": "mikrotik-01",
    "nas_ip_address": "192.168.1.1",
    "session_start": "2025-01-15T10:00:00",
    "session_stop": null,
    "session_duration": 3600,
    "input_octets": 1073741824,
    "output_octets": 2147483648,
    "terminate_cause": null,
    "status": "active"
  }
]
```

---

## Vouchers Endpoints

### GET /vouchers

List vouchers.

**Response:**
```json
[
  {
    "id": 1,
    "company_id": 1,
    "voucher_code": "ABCD1234-EFGH5678",
    "voucher_type": "single_use",
    "max_uses": 1,
    "current_uses": 0,
    "bandwidth_limit": "1M/1M",
    "time_limit_minutes": 60,
    "valid_from": null,
    "valid_until": "2025-12-31T23:59:59",
    "status": "active",
    "created_at": "2025-01-01T00:00:00"
  }
]
```

### POST /vouchers

Generate new vouchers.

**Request:**
```json
{
  "voucher_type": "single_use",
  "max_uses": 1,
  "quantity": 10,
  "time_limit_minutes": 60,
  "bandwidth_limit": "1M/1M",
  "valid_from": "2025-01-01T00:00:00",
  "valid_until": "2025-12-31T23:59:59"
}
```

**Response:**
Returns array of generated voucher objects.

---

## Dashboard Endpoints

### GET /dashboard/stats

Get dashboard statistics.

**Response:**
```json
{
  "hotspot_users": 150,
  "active_hotspot_users": 120,
  "devices": 300,
  "active_devices": 280,
  "active_sessions": 45,
  "firewalls": 5
}
```

---

## RADIUS Integration Endpoints

### POST /radius/authorize

FreeRADIUS REST authorization callback.

**Request:**
```json
{
  "username": "john_doe",
  "mac": "AA:BB:CC:DD:EE:FF",
  "nas": "mikrotik-01"
}
```

### POST /radius/accounting

FreeRADIUS REST accounting callback.

**Request:**
```json
{
  "session_id": "abc123",
  "username": "john_doe",
  "acct_type": "Start"
}
```

---

## Error Responses

### 400 Bad Request
```json
{
  "detail": "Validation error message"
}
```

### 401 Unauthorized
```json
{
  "detail": "Invalid token" or "Token expired"
}
```

### 403 Forbidden
```json
{
  "detail": "Insufficient permissions"
}
```

### 404 Not Found
```json
{
  "detail": "Resource not found"
}
```

### 500 Internal Server Error
```json
{
  "detail": "Internal server error"
}
```