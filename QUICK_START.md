# QUICK START GUIDE

Panduan cepat untuk memulai menggunakan API ini dalam 5 menit.

## ⚡ Setup Cepat (5 Menit)

### 1️⃣ Install Dependencies

```bash
pip install -r requirements.txt
```

**Atau manual:**
```bash
pip install Flask Flask-CORS SQLAlchemy PyJWT bcrypt python-dotenv requests
```

### 2️⃣ Jalankan Server

```bash
python app.py
```

**Output:**
```
API with Database & Authentication
============================================================

Server starting at http://localhost:5000
Database: SQLite (users.db)

Endpoints:
  POST   /api/register      - Register new user
  POST   /api/login         - Login user
  GET    /api/users         - Get all users (admin)
  GET    /api/users/<id>    - Get user profile
  PUT    /api/users/<id>    - Update user
  DELETE /api/users/<id>    - Delete user (admin)

Press Ctrl+C to stop server
============================================================
```

### 3️⃣ Test API

**Di terminal lain**, jalankan:

```bash
python test_api.py
```

Atau gunakan cURL/Postman (lihat di bawah).

---

## 🔧 Testing dengan cURL

### Register User

```bash
curl -X POST http://localhost:5000/api/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "password": "TestPass123!"
  }'
```

**Expected Response:**
```json
{
  "message": "User registered successfully",
  "user_id": 1,
  "username": "testuser",
  "email": "test@example.com"
}
```

### Login User & Dapatkan Token

```bash
curl -X POST http://localhost:5000/api/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "password": "TestPass123!"
  }'
```

**Expected Response:**
```json
{
  "message": "Login successful",
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "token_type": "Bearer",
  "user_info": {
    "user_id": 1,
    "username": "testuser",
    "email": "test@example.com",
    "role": "user"
  }
}
```

**📌 COPY TOKEN** dari response di atas untuk step berikutnya!

### Get User Profile (Gunakan Token)

```bash
curl -X GET http://localhost:5000/api/users/1 \
  -H "Authorization: Bearer <PASTE_TOKEN_HERE>"
```

**Replace `<PASTE_TOKEN_HERE>` dengan token dari login response**

**Expected Response:**
```json
{
  "id": 1,
  "username": "testuser",
  "email": "test@example.com",
  "role": "user",
  "is_active": true,
  "created_at": "2026-06-05T10:30:00"
}
```

### Update User Email

```bash
curl -X PUT http://localhost:5000/api/users/1 \
  -H "Authorization: Bearer <TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "newemail@example.com"
  }'
```

---

## 🖥️ Testing dengan Postman

1. **Download & Install Postman** dari https://www.postman.com/downloads/

2. **Buat New Request:**
   - Method: `POST`
   - URL: `http://localhost:5000/api/register`
   - Headers: `Content-Type: application/json`
   - Body (raw):
     ```json
     {
       "username": "postmanuser",
       "email": "postman@example.com",
       "password": "PostmanPass123!"
     }
     ```
   - Click **Send**

3. **Login:**
   - Method: `POST`
   - URL: `http://localhost:5000/api/login`
   - Body:
     ```json
     {
       "username": "postmanuser",
       "password": "PostmanPass123!"
     }
     ```
   - Click **Send**
   - Copy `access_token` dari response

4. **Get User Profile:**
   - Method: `GET`
   - URL: `http://localhost:5000/api/users/1`
   - Headers tab:
     - Key: `Authorization`
     - Value: `Bearer <PASTE_TOKEN>`
   - Click **Send**

---

## 📁 Project Structure

```
tugas 41/
├── app.py                      # Main Flask application
├── requirements.txt            # Python dependencies
├── .env                        # Environment variables
├── README.md                   # Full documentation
├── QUICK_START.md              # This file
├── API_EXAMPLES.md             # Detailed API examples
├── API_Database_Autentikasi.ipynb  # Interactive notebook
├── test_api.py                 # Automated test suite
└── users.db                    # SQLite database (auto-created)
```

---

## 🔐 Password Requirements

Password harus memenuhi kriteria berikut:
- ✓ Minimal 8 karakter
- ✓ Mengandung huruf (a-z, A-Z)
- ✓ Mengandung angka (0-9)
- ✓ Mengandung special character (!@#$%^&*)

**✓ Contoh password valid:**
- `SecurePass123!`
- `MyP@ssw0rd`
- `Test123!@#`

**✗ Contoh password invalid:**
- `password` (no numbers or special chars)
- `Pass123` (no special chars)
- `Pass!` (too short)

---

## 🌐 API Endpoints Quick Reference

| Endpoint | Method | Auth | Purpose |
|----------|--------|------|---------|
| `/api/register` | POST | ❌ | Register user baru |
| `/api/login` | POST | ❌ | Login & dapatkan token |
| `/api/users` | GET | ✅ Admin | List semua users |
| `/api/users/<id>` | GET | ✅ Token | Get user profile |
| `/api/users/<id>` | PUT | ✅ Token | Update user |
| `/api/users/<id>` | DELETE | ✅ Admin | Delete user |

**Legend:** ❌ = No Auth Required | ✅ = Token/Auth Required

---

## 🔍 Troubleshooting

### ❌ "Connection refused"
**Solusi:** Flask server tidak berjalan
```bash
python app.py
```

### ❌ "ModuleNotFoundError: No module named 'flask'"
**Solusi:** Install dependencies
```bash
pip install -r requirements.txt
```

### ❌ "Token is missing" (401)
**Solusi:** Tambahkan Authorization header
```bash
-H "Authorization: Bearer <TOKEN>"
```

### ❌ "Admin access required" (403)
**Solusi:** Gunakan admin account atau ubah role di database

### ❌ "Password must contain letters..."
**Solusi:** Password harus mengandung huruf, angka, dan special character

### ❌ "Database is locked"
**Solusi:** Tutup connection lain ke database, atau restart server

---

## 🧪 Running Automated Tests

```bash
python test_api.py
```

Script ini akan:
- ✓ Test user registration
- ✓ Test user login
- ✓ Test protected endpoints
- ✓ Test error handling
- ✓ Test authorization checks
- ✓ Test validation

---

## 📚 Learn More

- **Full API Documentation**: Buka `README.md`
- **Detailed API Examples**: Buka `API_EXAMPLES.md`
- **Interactive Notebook**: Buka `API_Database_Autentikasi.ipynb`

---

## 💡 Tips Penggunaan

1. **Token Expiration**: Token berlaku 30 menit. Login ulang jika expired.

2. **Authorization**: 
   - User biasa hanya bisa akses profil sendiri
   - Admin bisa akses semua user

3. **Database**: SQLite otomatis di-create saat server start. Untuk production gunakan MySQL/PostgreSQL.

4. **Postman**: Save requests di Postman untuk testing yang lebih mudah

5. **Curl**: Gunakan environment variable untuk token:
   ```bash
   TOKEN="eyJ0eXAi..."
   curl http://localhost:5000/api/users/1 -H "Authorization: Bearer $TOKEN"
   ```

---

## 🎯 Next Steps

Setelah berhasil test:

1. **Explore API_Database_Autentikasi.ipynb** - Interactive learning
2. **Baca README.md** - Full documentation
3. **Modify app.py** - Customize sesuai kebutuhan
4. **Production Setup** - Gunakan PostgreSQL, enable HTTPS, dll

---

## 🚀 Production Deployment Checklist

- [ ] Ganti SECRET_KEY dengan kunci yang kuat
- [ ] Ubah DATABASE_URL ke PostgreSQL/MySQL
- [ ] Enable HTTPS/SSL
- [ ] Setup environment variables
- [ ] Configure CORS dengan allowed domains
- [ ] Enable logging
- [ ] Setup monitoring
- [ ] Regular database backups
- [ ] Rate limiting
- [ ] API documentation (Swagger)

---

## 📧 Support

Jika ada pertanyaan atau error:
1. Check **Troubleshooting** section di atas
2. Check **API_EXAMPLES.md** untuk contoh lengkap
3. Baca **README.md** untuk dokumentasi detail

---

**Happy Coding!** 🎉

Dibuat: June 5, 2026
