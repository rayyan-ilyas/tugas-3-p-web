"""
Direct API testing without network - uses Flask test client
"""
import json
import sys
sys.path.insert(0, '.')

# Import Flask app
from app import app, User, SessionLocal, PasswordManager, TokenManager

# Create Flask test client
client = app.test_client()

print("\n" + "="*60)
print("DIRECT API TESTING (No Network Required)")
print("="*60 + "\n")

# Test 1: Register user
print("[TEST 1] User Registration")
import time
unique_id = str(int(time.time() * 1000))
response = client.post('/api/register', 
    json={
        'username': f'testuser_{unique_id}',
        'email': f'test_{unique_id}@example.com',
        'password': 'TestPass123!'
    }
)
print(f"Status: {response.status_code}")
print(f"Response: {json.dumps(response.json, indent=2)}\n")

if response.status_code == 201:
    user_id = response.json.get('user_id')
    username = response.json.get('username')
    print(f"✓ User registered successfully! ID: {user_id}\n")
    
    # Test 2: Login
    print("[TEST 2] User Login")
    response = client.post('/api/login',
        json={
            'username': username,
            'password': 'TestPass123!'
        }
    )
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json, indent=2)}\n")
    
    if response.status_code == 200:
        token = response.json.get('access_token')
        print(f"✓ Login successful! Token: {token[:20]}...\n")
        
        # Test 3: Get user profile
        print("[TEST 3] Get User Profile")
        response = client.get(f'/api/users/{user_id}',
            headers={'Authorization': f'Bearer {token}'}
        )
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json, indent=2)}\n")
        
        # Test 4: Update user
        print("[TEST 4] Update User")
        response = client.put(f'/api/users/{user_id}',
            json={'email': f'updated_{unique_id}@example.com'},
            headers={'Authorization': f'Bearer {token}'}
        )
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json, indent=2)}\n")

print("="*60)
print("TESTING COMPLETE")
print("="*60)
