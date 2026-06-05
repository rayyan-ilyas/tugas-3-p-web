# API dengan Database & Otentikasi

Implementasi lengkap REST API dengan integrasi database dan sistem otentikasi JWT.

## Fitur

✓ User Registration dengan validasi input  
✓ User Login dengan JWT Token  
✓ Password Hashing menggunakan bcrypt  
✓ Token-based Authentication  
✓ Role-based Access Control (Admin/User)  
✓ CRUD Operations dengan Authorization  
✓ Input Validation & Error Handling  
✓ Database Integration dengan SQLAlchemy ORM  
✓ CORS Support  

## Teknologi

- **Framework**: Flask
- **Database**: SQLAlchemy ORM (SQLite untuk demo)
- **Autentikasi**: JWT (JSON Web Tokens)
- **Password Hashing**: bcrypt
- **API Format**: RESTful JSON

## Instalasi

### 1. Clone atau Download Folder

```bash
cd tugas\ 41
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

Atau install secara manual:

```bash
pip install Flask Flask-CORS SQLAlchemy PyJWT bcrypt python-dotenv requests
```

### 3. Setup Environment Variables

Buat file `.env` di folder project:

```
FLASK_ENV=development
SECRET_KEY=your-super-secret-key-change-this
DATABASE_URL=sqlite:///./users.db
```

## Cara Menggunakan

### 1. Jalankan Server

```bash
python app.py
```

Server akan berjalan di `http://localhost:5000`

### 2. Testing dengan cURL atau Postman

#### Register User Baru

```bash
curl -X POST http://localhost:5000/api/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "email": "john@example.com",
    "password": "SecurePass123!"
  }'
```

**Response (201 Created):**
```json
{
  "message": "User registered successfully",
  "user_id": 1,
  "username": "john_doe",
  "email": "john@example.com"
}
```

#### Login User

```bash
curl -X POST http://localhost:5000/api/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "password": "SecurePass123!"
  }'
```

**Response (200 OK):**
```json
{
  "message": "Login successful",
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "token_type": "Bearer",
  "user_info": {
    "user_id": 1,
    "username": "john_doe",
    "email": "john@example.com",
    "role": "user"
  }
}
```

Copy `access_token` untuk mengakses endpoint yang dilindungi.

#### Get User Profile (Protected)

```bash
curl -X GET http://localhost:5000/api/users/1 \
  -H "Authorization: Bearer <ACCESS_TOKEN>"
```

**Response (200 OK):**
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

#### Update User Profile

```bash
curl -X PUT http://localhost:5000/api/users/1 \
  -H "Authorization: Bearer <ACCESS_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "newemail@example.com"
  }'
```

#### Get All Users (Admin Only)

```bash
curl -X GET http://localhost:5000/api/users \
  -H "Authorization: Bearer <ADMIN_TOKEN>"
```

#### Delete User (Admin Only)

```bash
curl -X DELETE http://localhost:5000/api/users/2 \
  -H "Authorization: Bearer <ADMIN_TOKEN>"
```

## API Endpoints Reference

| Method | Endpoint | Auth | Deskripsi |
|--------|----------|------|-----------|
| POST | `/api/register` | ❌ | Registrasi user baru |
| POST | `/api/login` | ❌ | Login & dapatkan token |
| GET | `/api/users` | ✅ Admin | Dapatkan semua users |
| GET | `/api/users/<id>` | ✅ Token | Dapatkan user profile |
| PUT | `/api/users/<id>` | ✅ Token | Update user profile |
| DELETE | `/api/users/<id>` | ✅ Admin | Hapus user |

## Validasi Input

### Username
- Minimum 3 karakter
- Maximum 50 karakter
- Hanya alphanumeric dan underscore
- Unique di database

### Email
- Format email yang valid
- Unique di database

### Password
- Minimum 8 karakter
- Harus mengandung huruf, angka, dan special character
- Di-hash menggunakan bcrypt sebelum disimpan

## Authorization & Authentication

### Token-based (JWT)

1. User login → dapatkan access token
2. Sertakan token di header: `Authorization: Bearer <TOKEN>`
3. Server verifikasi token sebelum memberikan akses

Token expires dalam 30 menit. User harus login ulang untuk dapatkan token baru.

### Role-based Access Control

- **user**: Bisa akses profil sendiri, tidak bisa akses data user lain
- **admin**: Bisa akses semua data user, edit role, hapus user

## Error Handling

API mengembalikan HTTP status codes yang tepat:

| Status | Meaning | Contoh |
|--------|---------|--------|
| 200 | OK | Login berhasil, data berhasil diambil |
| 201 | Created | User berhasil dibuat |
| 400 | Bad Request | Input tidak valid |
| 401 | Unauthorized | Token tidak dikirim atau invalid |
| 403 | Forbidden | Akses ditolak (bukan admin) |
| 404 | Not Found | User tidak ditemukan |
| 409 | Conflict | Username/email sudah terdaftar |
| 500 | Server Error | Error di server |

## Database Schema

### Users Table

```sql
CREATE TABLE users (
  id INTEGER PRIMARY KEY,
  username VARCHAR(50) UNIQUE NOT NULL,
  email VARCHAR(100) UNIQUE NOT NULL,
  password_hash VARCHAR(255) NOT NULL,
  role VARCHAR(20) DEFAULT 'user',
  is_active BOOLEAN DEFAULT TRUE,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

## Security Features

✓ **Password Hashing**: bcrypt dengan 12 rounds  
✓ **JWT Token**: Secure token-based authentication  
✓ **Input Validation**: Validasi semua input dari client  
✓ **Authorization Check**: Verifikasi permission sebelum akses  
✓ **CORS**: Kontrol akses dari domain lain  
✓ **Error Messages**: Tidak expose sensitive information  

## Deployment untuk Production

Untuk production, implementasikan:

1. **Database**: Gunakan PostgreSQL atau MySQL
2. **Secret Key**: Ganti dengan kunci yang kuat dan random
3. **HTTPS**: Enable SSL/TLS encryption
4. **Environment Variables**: Gunakan `.env` untuk secret keys
5. **Rate Limiting**: Cegah brute force attacks
6. **Logging**: Setup logging untuk debugging
7. **Monitoring**: Monitor server dan database
8. **Backups**: Regular database backups

Contoh production config:

```python
# app.py - Production
import os
from urllib.parse import quote_plus

DATABASE_URL = os.getenv("DATABASE_URL")
SECRET_KEY = os.getenv("SECRET_KEY")

app.config['JSON_SORT_KEYS'] = False
app.config['ENV'] = 'production'
```

## Testing

### Unit Testing

```python
import unittest
from app import app, User, SessionLocal

class TestAPI(unittest.TestCase):
    def setUp(self):
        self.app = app.test_client()
    
    def test_register(self):
        response = self.app.post('/api/register', json={
            'username': 'testuser',
            'email': 'test@example.com',
            'password': 'TestPass123!'
        })
        self.assertEqual(response.status_code, 201)
    
    def test_login(self):
        response = self.app.post('/api/login', json={
            'username': 'testuser',
            'password': 'TestPass123!'
        })
        self.assertEqual(response.status_code, 200)

if __name__ == '__main__':
    unittest.main()
```

## Troubleshooting

### "Connection refused" error
Server tidak sedang berjalan. Jalankan dengan `python app.py`

### "Token expired" error
Token validity hanya 30 menit. Login ulang untuk dapatkan token baru.

### "Invalid username or password"
Pastikan username dan password benar (case-sensitive).

### Database file not found
Database akan auto-created saat server pertama kali berjalan.

### "bcrypt not installed" error
```bash
pip install bcrypt
```

## Next Steps / Improvement Ideas

- [ ] Add email verification
- [ ] Implement password reset functionality
- [ ] Add refresh tokens
- [ ] Implement two-factor authentication (2FA)
- [ ] Add rate limiting
- [ ] Setup logging dan monitoring
- [ ] Create comprehensive test suite
- [ ] Add API documentation (Swagger/OpenAPI)
- [ ] Implement caching (Redis)
- [ ] Add audit logging

## Resources

- [Flask Documentation](https://flask.palletsprojects.com/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [JWT Documentation](https://jwt.io/)
- [bcrypt Documentation](https://github.com/pyca/bcrypt)
- [OWASP Security Guidelines](https://owasp.org/)

## License

MIT License - Feel free to use for learning purposes

## Author

Created for educational purposes

---

**Happy Coding!** 🚀
