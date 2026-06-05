# API Request Examples

Dokumentasi lengkap dengan contoh request untuk semua endpoints.

## Base URL
```
http://localhost:5000
```

## Content-Type
Semua requests harus menggunakan:
```
Content-Type: application/json
```

---

## 1. REGISTER USER

**Endpoint**: `POST /api/register`  
**Auth**: ❌ No authentication required  
**Status Code**: 201 Created

### Request

```bash
curl -X POST http://localhost:5000/api/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "email": "john@example.com",
    "password": "SecurePass123!"
  }'
```

### Request Body

```json
{
  "username": "john_doe",
  "email": "john@example.com",
  "password": "SecurePass123!"
}
```

### Validation Rules

- **username**: 3-50 characters, alphanumeric + underscore, unique
- **email**: Valid email format, unique
- **password**: Min 8 chars, must contain letters, digits, special chars

### Successful Response (201)

```json
{
  "message": "User registered successfully",
  "user_id": 1,
  "username": "john_doe",
  "email": "john@example.com"
}
```

### Error Responses

**Duplicate username (409)**:
```json
{
  "message": "Username already exists"
}
```

**Duplicate email (409)**:
```json
{
  "message": "Email already exists"
}
```

**Invalid password (400)**:
```json
{
  "message": "Password: Password must contain letters, digits, and special characters"
}
```

**Invalid email (400)**:
```json
{
  "message": "Email: Invalid email format"
}
```

---

## 2. LOGIN USER

**Endpoint**: `POST /api/login`  
**Auth**: ❌ No authentication required  
**Status Code**: 200 OK

### Request

```bash
curl -X POST http://localhost:5000/api/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "password": "SecurePass123!"
  }'
```

### Request Body

```json
{
  "username": "john_doe",
  "password": "SecurePass123!"
}
```

### Successful Response (200)

```json
{
  "message": "Login successful",
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJ1c2VyX2lkIjoxLCJ1c2VybmFtZSI6ImpvaG5fZG9lIiwicm9sZSI6InVzZXIiLCJleHAiOjE2MjMyMzQyMDB9.abc123...",
  "token_type": "Bearer",
  "user_info": {
    "user_id": 1,
    "username": "john_doe",
    "email": "john@example.com",
    "role": "user"
  }
}
```

**Token expiration**: 30 minutes from login time

### Error Responses

**Invalid credentials (401)**:
```json
{
  "message": "Invalid credentials"
}
```

**Missing fields (400)**:
```json
{
  "message": "Missing username or password"
}
```

---

## 3. GET ALL USERS

**Endpoint**: `GET /api/users`  
**Auth**: ✅ Admin role required  
**Status Code**: 200 OK

### Request

```bash
curl -X GET http://localhost:5000/api/users \
  -H "Authorization: Bearer <ADMIN_TOKEN>"
```

### Headers

```
Authorization: Bearer eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...
```

### Successful Response (200)

```json
{
  "users": [
    {
      "id": 1,
      "username": "john_doe",
      "email": "john@example.com",
      "role": "user",
      "is_active": true,
      "created_at": "2026-06-05T10:30:00"
    },
    {
      "id": 2,
      "username": "jane_smith",
      "email": "jane@example.com",
      "role": "user",
      "is_active": true,
      "created_at": "2026-06-05T10:35:00"
    },
    {
      "id": 3,
      "username": "admin",
      "email": "admin@example.com",
      "role": "admin",
      "is_active": true,
      "created_at": "2026-06-05T10:40:00"
    }
  ]
}
```

### Error Responses

**Missing token (401)**:
```json
{
  "message": "Token is missing"
}
```

**Non-admin access (403)**:
```json
{
  "message": "Admin access required"
}
```

**Invalid token (401)**:
```json
{
  "message": "Invalid token"
}
```

---

## 4. GET USER PROFILE

**Endpoint**: `GET /api/users/<user_id>`  
**Auth**: ✅ Token required (user can only access own profile, admin can access all)  
**Status Code**: 200 OK

### Request

```bash
curl -X GET http://localhost:5000/api/users/1 \
  -H "Authorization: Bearer <TOKEN>"
```

### URL Parameters

- `user_id` (integer): ID user yang ingin diambil

### Headers

```
Authorization: Bearer eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...
```

### Successful Response (200)

```json
{
  "id": 1,
  "username": "john_doe",
  "email": "john@example.com",
  "role": "user",
  "is_active": true,
  "created_at": "2026-06-05T10:30:00"
}
```

### Error Responses

**User not found (404)**:
```json
{
  "message": "User not found"
}
```

**Unauthorized access (403)** - Regular user trying to access other user:
```json
{
  "message": "Unauthorized access"
}
```

**Missing token (401)**:
```json
{
  "message": "Token is missing"
}
```

---

## 5. UPDATE USER PROFILE

**Endpoint**: `PUT /api/users/<user_id>`  
**Auth**: ✅ Token required (user can only update own profile, admin can update all)  
**Status Code**: 200 OK

### Request

```bash
curl -X PUT http://localhost:5000/api/users/1 \
  -H "Authorization: Bearer <TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "newemail@example.com"
  }'
```

### URL Parameters

- `user_id` (integer): ID user yang ingin diupdate

### Request Body (Optional)

```json
{
  "email": "newemail@example.com",
  "role": "admin",       // Admin only
  "is_active": false     // Admin only
}
```

### Successful Response (200)

```json
{
  "message": "User updated successfully",
  "id": 1,
  "username": "john_doe",
  "email": "newemail@example.com",
  "role": "user"
}
```

### Error Responses

**Email already in use (409)**:
```json
{
  "message": "Email already in use"
}
```

**Unauthorized access (403)**:
```json
{
  "message": "Unauthorized access"
}
```

**User not found (404)**:
```json
{
  "message": "User not found"
}
```

---

## 6. DELETE USER

**Endpoint**: `DELETE /api/users/<user_id>`  
**Auth**: ✅ Admin role required  
**Status Code**: 200 OK

### Request

```bash
curl -X DELETE http://localhost:5000/api/users/2 \
  -H "Authorization: Bearer <ADMIN_TOKEN>"
```

### URL Parameters

- `user_id` (integer): ID user yang ingin dihapus

### Headers

```
Authorization: Bearer eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...
```

### Successful Response (200)

```json
{
  "message": "User deleted successfully"
}
```

### Error Responses

**Cannot delete own account (400)**:
```json
{
  "message": "Cannot delete your own account"
}
```

**User not found (404)**:
```json
{
  "message": "User not found"
}
```

**Non-admin access (403)**:
```json
{
  "message": "Admin access required"
}
```

---

## POSTMAN COLLECTION

Import collection di Postman untuk testing yang lebih mudah:

```json
{
  "info": {
    "name": "API Database Authentication",
    "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"
  },
  "item": [
    {
      "name": "Register",
      "request": {
        "method": "POST",
        "header": [
          {
            "key": "Content-Type",
            "value": "application/json"
          }
        ],
        "body": {
          "mode": "raw",
          "raw": "{\"username\":\"john_doe\",\"email\":\"john@example.com\",\"password\":\"SecurePass123!\"}"
        },
        "url": {
          "raw": "http://localhost:5000/api/register",
          "protocol": "http",
          "host": ["localhost"],
          "port": "5000",
          "path": ["api", "register"]
        }
      }
    },
    {
      "name": "Login",
      "request": {
        "method": "POST",
        "header": [
          {
            "key": "Content-Type",
            "value": "application/json"
          }
        ],
        "body": {
          "mode": "raw",
          "raw": "{\"username\":\"john_doe\",\"password\":\"SecurePass123!\"}"
        },
        "url": {
          "raw": "http://localhost:5000/api/login",
          "protocol": "http",
          "host": ["localhost"],
          "port": "5000",
          "path": ["api", "login"]
        }
      }
    },
    {
      "name": "Get User",
      "request": {
        "method": "GET",
        "header": [
          {
            "key": "Authorization",
            "value": "Bearer {{token}}"
          }
        ],
        "url": {
          "raw": "http://localhost:5000/api/users/1",
          "protocol": "http",
          "host": ["localhost"],
          "port": "5000",
          "path": ["api", "users", "1"]
        }
      }
    }
  ]
}
```

---

## HTTP STATUS CODES REFERENCE

| Code | Status | Meaning |
|------|--------|---------|
| 200 | OK | Request successful |
| 201 | Created | Resource successfully created |
| 400 | Bad Request | Invalid request data |
| 401 | Unauthorized | Authentication required |
| 403 | Forbidden | Access denied |
| 404 | Not Found | Resource not found |
| 409 | Conflict | Duplicate resource |
| 500 | Server Error | Internal server error |

---

## AUTHENTICATION FLOW DIAGRAM

```
Client                              Server
  |                                   |
  |--- POST /api/register ----------->|
  |                                   | Hash password, save to DB
  |<--------- 201 Created ------------|
  |                                   |
  |--- POST /api/login ------------->|
  |  (username, password)             | Verify password, create JWT
  |<--------- 200 OK -----token------|
  |  {access_token: "..."}            |
  |                                   |
  |--- GET /api/users/1 ------------>|
  |  (Header: Authorization: Bearer..)| Verify token
  |                                   | Check authorization
  |<--------- 200 OK -----data--------|
  |  {user data}                      |
```

---

## CURL WINDOWS COMMAND EXAMPLES

### Windows Command Prompt

```batch
REM Register
curl -X POST http://localhost:5000/api/register -H "Content-Type: application/json" -d "{\"username\":\"testuser\",\"email\":\"test@example.com\",\"password\":\"TestPass123!\"}"

REM Login
curl -X POST http://localhost:5000/api/login -H "Content-Type: application/json" -d "{\"username\":\"testuser\",\"password\":\"TestPass123!\"}"

REM Get User (ganti TOKEN dengan token dari login)
curl -X GET http://localhost:5000/api/users/1 -H "Authorization: Bearer TOKEN"
```

### Windows PowerShell

```powershell
# Register
$body = @{
    username = "testuser"
    email = "test@example.com"
    password = "TestPass123!"
} | ConvertTo-Json

Invoke-WebRequest -Uri "http://localhost:5000/api/register" `
  -Method POST `
  -Headers @{"Content-Type"="application/json"} `
  -Body $body

# Login
$loginBody = @{
    username = "testuser"
    password = "TestPass123!"
} | ConvertTo-Json

Invoke-WebRequest -Uri "http://localhost:5000/api/login" `
  -Method POST `
  -Headers @{"Content-Type"="application/json"} `
  -Body $loginBody
```

---

## TIPS

1. **Copy Token**: Setelah login, copy value `access_token` dari response
2. **Use Token**: Gunakan token di header Authorization untuk protected endpoints
3. **Token Expires**: Token valid 30 menit, login ulang jika expired
4. **Admin Testing**: Ubah role user ke "admin" di database untuk test admin endpoints
5. **Check Response**: Always check HTTP status code dan message untuk debugging

