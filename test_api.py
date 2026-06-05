"""
API Testing Script
Test semua endpoints dengan berbagai skenario
"""

import requests
import json
import time

BASE_URL = "http://localhost:5000"

class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    BLUE = '\033[94m'
    YELLOW = '\033[93m'
    END = '\033[0m'

def print_header(text):
    print(f"\n{Colors.BLUE}{'='*60}")
    print(f"{text}")
    print(f"{'='*60}{Colors.END}\n")

def print_success(text):
    print(f"{Colors.GREEN}✓ {text}{Colors.END}")

def print_error(text):
    print(f"{Colors.RED}✗ {text}{Colors.END}")

def print_info(text):
    print(f"{Colors.YELLOW}ℹ {text}{Colors.END}")

def test_register():
    """Test user registration"""
    print_header("TEST 1: USER REGISTRATION")
    
    test_users = [
        {
            "username": "john_doe",
            "email": "john@example.com",
            "password": "John123!@#"
        },
        {
            "username": "jane_smith",
            "email": "jane@example.com",
            "password": "Jane123!@#"
        },
        {
            "username": "admin",
            "email": "admin@example.com",
            "password": "Admin123!@#"
        }
    ]
    
    for user in test_users:
        try:
            response = requests.post(
                f"{BASE_URL}/api/register",
                json=user,
                timeout=5
            )
            
            if response.status_code == 201:
                print_success(f"Register {user['username']}: {response.json()['message']}")
            else:
                print_error(f"Register {user['username']}: {response.json()['message']}")
                
        except requests.exceptions.ConnectionError:
            print_error("Cannot connect to server. Make sure Flask is running.")
            return None
        except Exception as e:
            print_error(f"Error: {str(e)}")
    
    return test_users

def test_login(users):
    """Test user login"""
    print_header("TEST 2: USER LOGIN")
    
    user = users[0]
    try:
        response = requests.post(
            f"{BASE_URL}/api/login",
            json={
                "username": user['username'],
                "password": user['password']
            },
            timeout=5
        )
        
        if response.status_code == 200:
            data = response.json()
            print_success(f"Login {user['username']}: {data['message']}")
            print_info(f"Token: {data['access_token'][:50]}...")
            return data['access_token']
        else:
            print_error(f"Login failed: {response.json()['message']}")
            return None
            
    except Exception as e:
        print_error(f"Error: {str(e)}")
        return None

def test_protected_endpoint(token):
    """Test accessing protected endpoint"""
    print_header("TEST 3: PROTECTED ENDPOINT")
    
    if not token:
        print_error("No token available. Skipping this test.")
        return
    
    try:
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.get(
            f"{BASE_URL}/api/users/1",
            headers=headers,
            timeout=5
        )
        
        if response.status_code == 200:
            print_success("Access protected endpoint (GET /api/users/1)")
            data = response.json()
            print_info(f"User: {data['username']} ({data['email']})")
        else:
            print_error(f"Access denied: {response.json()['message']}")
            
    except Exception as e:
        print_error(f"Error: {str(e)}")

def test_unauthorized_access():
    """Test accessing protected endpoint without token"""
    print_header("TEST 4: UNAUTHORIZED ACCESS")
    
    try:
        response = requests.get(
            f"{BASE_URL}/api/users/1",
            timeout=5
        )
        
        if response.status_code == 401:
            print_success("Correctly denied access (401)")
            print_info(f"Response: {response.json()['message']}")
        else:
            print_error(f"Unexpected response: {response.status_code}")
            
    except Exception as e:
        print_error(f"Error: {str(e)}")

def test_invalid_login():
    """Test login with invalid credentials"""
    print_header("TEST 5: INVALID LOGIN")
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/login",
            json={
                "username": "invalid_user",
                "password": "wrongpassword"
            },
            timeout=5
        )
        
        if response.status_code == 401:
            print_success("Correctly rejected invalid credentials (401)")
            print_info(f"Response: {response.json()['message']}")
        else:
            print_error(f"Unexpected response: {response.status_code}")
            
    except Exception as e:
        print_error(f"Error: {str(e)}")

def test_invalid_registration():
    """Test registration with invalid data"""
    print_header("TEST 6: INVALID REGISTRATION")
    
    invalid_tests = [
        {
            "name": "Short password",
            "data": {
                "username": "testuser",
                "email": "test@example.com",
                "password": "short"
            }
        },
        {
            "name": "Invalid email",
            "data": {
                "username": "testuser2",
                "email": "invalid-email",
                "password": "ValidPass123!"
            }
        },
        {
            "name": "Short username",
            "data": {
                "username": "ab",
                "email": "test2@example.com",
                "password": "ValidPass123!"
            }
        }
    ]
    
    for test in invalid_tests:
        try:
            response = requests.post(
                f"{BASE_URL}/api/register",
                json=test['data'],
                timeout=5
            )
            
            if response.status_code >= 400:
                print_success(f"{test['name']}: Correctly rejected")
                print_info(f"  Reason: {response.json()['message']}")
            else:
                print_error(f"{test['name']}: Should have been rejected")
                
        except Exception as e:
            print_error(f"Error: {str(e)}")

def test_update_user(token):
    """Test update user profile"""
    print_header("TEST 7: UPDATE USER PROFILE")
    
    if not token:
        print_error("No token available. Skipping this test.")
        return
    
    try:
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.put(
            f"{BASE_URL}/api/users/1",
            json={"email": "newemail@example.com"},
            headers=headers,
            timeout=5
        )
        
        if response.status_code == 200:
            print_success("Update user profile: Success")
            data = response.json()
            print_info(f"New email: {data['email']}")
        else:
            print_error(f"Update failed: {response.json()['message']}")
            
    except Exception as e:
        print_error(f"Error: {str(e)}")

def test_duplicate_username(users):
    """Test registration with duplicate username"""
    print_header("TEST 8: DUPLICATE USERNAME")
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/register",
            json={
                "username": users[0]['username'],  # Duplicate
                "email": "different@example.com",
                "password": "ValidPass123!"
            },
            timeout=5
        )
        
        if response.status_code == 409:
            print_success("Correctly rejected duplicate username (409)")
            print_info(f"Response: {response.json()['message']}")
        else:
            print_error(f"Unexpected response: {response.status_code}")
            
    except Exception as e:
        print_error(f"Error: {str(e)}")

def test_expired_token():
    """Test token verification"""
    print_header("TEST 9: INVALID TOKEN")
    
    try:
        headers = {"Authorization": "Bearer invalid.token.here"}
        response = requests.get(
            f"{BASE_URL}/api/users/1",
            headers=headers,
            timeout=5
        )
        
        if response.status_code == 401:
            print_success("Correctly rejected invalid token (401)")
            print_info(f"Response: {response.json()['message']}")
        else:
            print_error(f"Unexpected response: {response.status_code}")
            
    except Exception as e:
        print_error(f"Error: {str(e)}")

def main():
    """Run all tests"""
    print("\n")
    print("╔" + "="*58 + "╗")
    print("║" + " "*58 + "║")
    print("║" + "  API TESTING SUITE - Database & Authentication  ".center(58) + "║")
    print("║" + " "*58 + "║")
    print("╚" + "="*58 + "╝")
    
    print_info("Starting tests... Make sure Flask server is running!")
    print_info(f"Target: {BASE_URL}")
    time.sleep(2)
    
    # Run tests in order
    users = test_register()
    if not users:
        return
    
    token = test_login(users)
    
    test_unauthorized_access()
    test_invalid_login()
    test_invalid_registration()
    test_duplicate_username(users)
    test_expired_token()
    
    if token:
        test_protected_endpoint(token)
        test_update_user(token)
    
    # Summary
    print_header("TEST SUMMARY")
    print_success("All tests completed!")
    print_info("Check results above for any failures")
    print("\n")

if __name__ == '__main__':
    main()
