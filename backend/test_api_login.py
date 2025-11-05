"""
Test Login API directly with requests
"""
import requests
import json

# API URL
BASE_URL = "http://localhost:8000"

def test_login():
    """Test login endpoint"""
    print("[TEST] Testing login API endpoint...")
    print(f"URL: {BASE_URL}/api/auth/login")
    
    # Test credentials
    credentials = {
        "email": "test@test.com",
        "password": "Test123456"
    }
    
    print(f"\nCredentials:")
    print(f"  Email: {credentials['email']}")
    print(f"  Password: {credentials['password']}")
    
    try:
        # Make POST request
        response = requests.post(
            f"{BASE_URL}/api/auth/login",
            json=credentials,
            headers={"Content-Type": "application/json"}
        )
        
        print(f"\n[RESPONSE]")
        print(f"  Status Code: {response.status_code}")
        print(f"  Headers: {dict(response.headers)}")
        
        # Try to parse JSON
        try:
            data = response.json()
            print(f"  Body: {json.dumps(data, indent=2)}")
            
            if response.status_code == 200:
                print("\n[SUCCESS] Login successful!")
                print(f"  Token: {data.get('token', 'N/A')[:50]}...")
                print(f"  User: {data.get('user', {})}")
            else:
                print(f"\n[ERROR] Login failed!")
                print(f"  Detail: {data.get('detail', 'Unknown error')}")
                
        except json.JSONDecodeError:
            print(f"  Body (raw): {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("\n[ERROR] Cannot connect to backend!")
        print("Make sure the backend is running on http://localhost:8000")
    except Exception as e:
        print(f"\n[ERROR] Unexpected error: {e}")

def test_register():
    """Test register endpoint"""
    print("\n\n[TEST] Testing register API endpoint...")
    print(f"URL: {BASE_URL}/api/auth/register")
    
    # Test user data
    user_data = {
        "name": "Test User New",
        "email": "newuser@test.com",
        "password": "NewPass123"
    }
    
    print(f"\nUser Data:")
    print(f"  Name: {user_data['name']}")
    print(f"  Email: {user_data['email']}")
    print(f"  Password: {user_data['password']}")
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/auth/register",
            json=user_data,
            headers={"Content-Type": "application/json"}
        )
        
        print(f"\n[RESPONSE]")
        print(f"  Status Code: {response.status_code}")
        
        data = response.json()
        print(f"  Body: {json.dumps(data, indent=2)}")
        
        if response.status_code == 200:
            print("\n[SUCCESS] Registration successful!")
        else:
            print(f"\n[INFO] Registration response: {data.get('detail', 'Unknown')}")
            
    except Exception as e:
        print(f"\n[ERROR] {e}")

if __name__ == "__main__":
    test_login()
    test_register()

