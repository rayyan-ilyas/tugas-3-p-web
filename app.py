"""
API with Database & Authentication
Simple Flask REST API with JWT Authentication and Database Integration
"""

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Boolean
from sqlalchemy.orm import declarative_base, sessionmaker, Session
import jwt
import bcrypt
from functools import wraps
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# ===== CONFIGURATION =====
DATABASE_URL = "sqlite:///./users.db"
SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# ===== DATABASE SETUP =====
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    """Get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ===== DATABASE MODELS =====
class User(Base):
    """User Model"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    role = Column(String(20), default="user")
    
    def __repr__(self):
        return f"<User(id={self.id}, username='{self.username}')>"

# Create tables
Base.metadata.create_all(bind=engine)

# ===== PASSWORD MANAGEMENT =====
class PasswordManager:
    """Password hashing and verification"""
    
    @staticmethod
    def hash_password(password: str) -> str:
        salt = bcrypt.gensalt(rounds=12)
        hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
        return hashed.decode('utf-8')
    
    @staticmethod
    def verify_password(password: str, hashed_password: str) -> bool:
        return bcrypt.checkpw(password.encode('utf-8'), hashed_password.encode('utf-8'))

# ===== TOKEN MANAGEMENT =====
class TokenManager:
    """JWT token management"""
    
    @staticmethod
    def create_access_token(data: dict, expires_delta: timedelta = None) -> str:
        to_encode = data.copy()
        
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
        return encoded_jwt
    
    @staticmethod
    def verify_token(token: str) -> dict:
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
            user_id = payload.get("user_id")
            if user_id is None:
                return None
            return payload
        except jwt.ExpiredSignatureError:
            raise Exception("Token expired")
        except jwt.InvalidTokenError:
            raise Exception("Invalid token")

# ===== DECORATORS =====
def token_required(f):
    """Decorator to require JWT token"""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            try:
                token = auth_header.split(" ")[1]
            except IndexError:
                return jsonify({'message': 'Invalid token format'}), 401
        
        if not token:
            return jsonify({'message': 'Token is missing'}), 401
        
        try:
            data = TokenManager.verify_token(token)
            current_user_id = data['user_id']
        except Exception as e:
            return jsonify({'message': str(e)}), 401
        
        return f(current_user_id, *args, **kwargs)
    
    return decorated

def admin_required(f):
    """Decorator to require admin role"""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            try:
                token = auth_header.split(" ")[1]
            except IndexError:
                return jsonify({'message': 'Invalid token format'}), 401
        
        if not token:
            return jsonify({'message': 'Token is missing'}), 401
        
        try:
            data = TokenManager.verify_token(token)
            if data.get('role') != 'admin':
                return jsonify({'message': 'Admin access required'}), 403
            current_user_id = data['user_id']
        except Exception as e:
            return jsonify({'message': str(e)}), 401
        
        return f(current_user_id, *args, **kwargs)
    
    return decorated

# ===== INPUT VALIDATION =====
class InputValidator:
    """Input validation"""
    
    @staticmethod
    def validate_username(username: str) -> tuple:
        if not username or len(username) < 3:
            return False, "Username minimum 3 characters"
        if len(username) > 50:
            return False, "Username maximum 50 characters"
        if not username.replace('_', '').isalnum():
            return False, "Username only alphanumeric and underscore"
        return True, ""
    
    @staticmethod
    def validate_email(email: str) -> tuple:
        import re
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(pattern, email):
            return False, "Invalid email format"
        return True, ""
    
    @staticmethod
    def validate_password(password: str) -> tuple:
        if not password or len(password) < 8:
            return False, "Password minimum 8 characters"
        
        has_letter = any(c.isalpha() for c in password)
        has_digit = any(c.isdigit() for c in password)
        has_special = any(not c.isalnum() for c in password)
        
        if not (has_letter and has_digit and has_special):
            return False, "Password must contain letters, digits, and special characters"
        
        return True, ""

# ===== FLASK APP =====
app = Flask(__name__)
CORS(app)

# ===== ERROR HANDLERS =====
@app.errorhandler(400)
def bad_request(error):
    return jsonify({'message': 'Bad Request', 'error': 'Invalid request'}), 400

@app.errorhandler(401)
def unauthorized(error):
    return jsonify({'message': 'Unauthorized', 'error': 'Authentication required'}), 401

@app.errorhandler(403)
def forbidden(error):
    return jsonify({'message': 'Forbidden', 'error': 'Insufficient permissions'}), 403

@app.errorhandler(404)
def not_found(error):
    return jsonify({'message': 'Not Found', 'error': 'Resource not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'message': 'Internal Server Error', 'error': 'Server error'}), 500

# ===== ENDPOINTS =====

@app.route('/', methods=['GET'])
def index():
    """Serve web dashboard"""
    try:
        return send_from_directory('.', 'index.html')
    except:
        return jsonify({
            'message': 'API with Database & Authentication',
            'version': '1.0.0',
            'endpoints': {
                'register': 'POST /api/register',
                'login': 'POST /api/login',
                'get_users': 'GET /api/users (admin)',
                'get_user': 'GET /api/users/<id>',
                'update_user': 'PUT /api/users/<id>',
                'delete_user': 'DELETE /api/users/<id> (admin)'
            }
        }), 200

@app.route('/api/register', methods=['POST'])
def register():
    """Register new user"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'message': 'Request body is empty'}), 400
        
        username = data.get('username', '').strip()
        email = data.get('email', '').strip()
        password = data.get('password', '')
        
        # Validate
        valid, msg = InputValidator.validate_username(username)
        if not valid:
            return jsonify({'message': f'Username: {msg}'}), 400
        
        valid, msg = InputValidator.validate_email(email)
        if not valid:
            return jsonify({'message': f'Email: {msg}'}), 400
        
        valid, msg = InputValidator.validate_password(password)
        if not valid:
            return jsonify({'message': f'Password: {msg}'}), 400
        
        db = SessionLocal()
        
        # Check duplicate
        existing = db.query(User).filter(
            (User.username == username) | (User.email == email)
        ).first()
        
        if existing:
            db.close()
            if existing.username == username:
                return jsonify({'message': 'Username already exists'}), 409
            else:
                return jsonify({'message': 'Email already exists'}), 409
        
        # Create user
        new_user = User(
            username=username,
            email=email,
            password_hash=PasswordManager.hash_password(password)
        )
        
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        db.close()
        
        return jsonify({
            'message': 'User registered successfully',
            'user_id': new_user.id,
            'username': new_user.username,
            'email': new_user.email
        }), 201
        
    except Exception as e:
        return jsonify({'message': f'Error: {str(e)}'}), 500

@app.route('/api/login', methods=['POST'])
def login():
    """Login user"""
    try:
        data = request.get_json()
        
        if not data or not data.get('username') or not data.get('password'):
            return jsonify({'message': 'Missing username or password'}), 400
        
        db = SessionLocal()
        user = db.query(User).filter(User.username == data['username']).first()
        
        if not user or not PasswordManager.verify_password(data['password'], user.password_hash):
            db.close()
            return jsonify({'message': 'Invalid credentials'}), 401
        
        # Create token
        access_token = TokenManager.create_access_token(
            data={
                "user_id": user.id,
                "username": user.username,
                "role": user.role
            }
        )
        
        db.close()
        
        return jsonify({
            'message': 'Login successful',
            'access_token': access_token,
            'token_type': 'Bearer',
            'user_info': {
                'user_id': user.id,
                'username': user.username,
                'email': user.email,
                'role': user.role
            }
        }), 200
        
    except Exception as e:
        return jsonify({'message': f'Error: {str(e)}'}), 500

@app.route('/api/users', methods=['GET'])
@admin_required
def get_all_users(current_user_id):
    """Get all users (admin only)"""
    try:
        db = SessionLocal()
        users = db.query(User).all()
        db.close()
        
        users_data = [
            {
                'id': u.id,
                'username': u.username,
                'email': u.email,
                'role': u.role,
                'is_active': u.is_active,
                'created_at': u.created_at.isoformat()
            }
            for u in users
        ]
        
        return jsonify({'users': users_data}), 200
        
    except Exception as e:
        return jsonify({'message': f'Error: {str(e)}'}), 500

@app.route('/api/users/<int:user_id>', methods=['GET'])
@token_required
def get_user(current_user_id, user_id):
    """Get user profile"""
    try:
        db = SessionLocal()
        
        # Authorization check
        current_user = db.query(User).filter(User.id == current_user_id).first()
        
        if current_user.role != 'admin' and current_user_id != user_id:
            db.close()
            return jsonify({'message': 'Unauthorized access'}), 403
        
        user = db.query(User).filter(User.id == user_id).first()
        
        if not user:
            db.close()
            return jsonify({'message': 'User not found'}), 404
        
        db.close()
        
        return jsonify({
            'id': user.id,
            'username': user.username,
            'email': user.email,
            'role': user.role,
            'is_active': user.is_active,
            'created_at': user.created_at.isoformat()
        }), 200
        
    except Exception as e:
        return jsonify({'message': f'Error: {str(e)}'}), 500

@app.route('/api/users/<int:user_id>', methods=['PUT'])
@token_required
def update_user(current_user_id, user_id):
    """Update user profile"""
    try:
        db = SessionLocal()
        
        # Authorization check
        current_user = db.query(User).filter(User.id == current_user_id).first()
        
        if current_user.role != 'admin' and current_user_id != user_id:
            db.close()
            return jsonify({'message': 'Unauthorized access'}), 403
        
        user = db.query(User).filter(User.id == user_id).first()
        
        if not user:
            db.close()
            return jsonify({'message': 'User not found'}), 404
        
        data = request.get_json()
        
        # Update email
        if 'email' in data:
            valid, msg = InputValidator.validate_email(data['email'])
            if not valid:
                db.close()
                return jsonify({'message': f'Email: {msg}'}), 400
            
            existing = db.query(User).filter(
                (User.email == data['email']) & (User.id != user_id)
            ).first()
            if existing:
                db.close()
                return jsonify({'message': 'Email already in use'}), 409
            user.email = data['email']
        
        # Admin only fields
        if current_user.role == 'admin':
            if 'role' in data:
                user.role = data['role']
            if 'is_active' in data:
                user.is_active = data['is_active']
        
        db.commit()
        db.refresh(user)
        db.close()
        
        return jsonify({
            'message': 'User updated successfully',
            'id': user.id,
            'username': user.username,
            'email': user.email,
            'role': user.role
        }), 200
        
    except Exception as e:
        return jsonify({'message': f'Error: {str(e)}'}), 500

@app.route('/api/users/<int:user_id>', methods=['DELETE'])
@admin_required
def delete_user(current_user_id, user_id):
    """Delete user (admin only)"""
    try:
        if current_user_id == user_id:
            return jsonify({'message': 'Cannot delete your own account'}), 400
        
        db = SessionLocal()
        user = db.query(User).filter(User.id == user_id).first()
        
        if not user:
            db.close()
            return jsonify({'message': 'User not found'}), 404
        
        db.delete(user)
        db.commit()
        db.close()
        
        return jsonify({'message': 'User deleted successfully'}), 200
        
    except Exception as e:
        return jsonify({'message': f'Error: {str(e)}'}), 500

# ===== RUN APP =====
if __name__ == '__main__':
    # Create database tables
    Base.metadata.create_all(bind=engine)
    
    print("=" * 60)
    print("API with Database & Authentication")
    print("=" * 60)
    print("\nServer starting at http://localhost:5000")
    print("Database: SQLite (users.db)")
    print("\nEndpoints:")
    print("  POST   /api/register      - Register new user")
    print("  POST   /api/login         - Login user")
    print("  GET    /api/users         - Get all users (admin)")
    print("  GET    /api/users/<id>    - Get user profile")
    print("  PUT    /api/users/<id>    - Update user")
    print("  DELETE /api/users/<id>    - Delete user (admin)")
    print("\nPress Ctrl+C to stop server")
    print("=" * 60 + "\n")
    
    app.run(debug=False, host='0.0.0.0', port=5000, use_reloader=False, threaded=True)
