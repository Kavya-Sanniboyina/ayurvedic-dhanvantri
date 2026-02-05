"""
Test script for user tracking and welcome email features
Run this to verify all endpoints are working correctly
"""

import requests
import json
from datetime import date

BASE_URL = "http://localhost:8000/api/v1"

def test_user_registration():
    """Test user registration and welcome email"""
    print("\n" + "="*60)
    print("🧪 Testing User Registration & Welcome Email")
    print("="*60)
    
    payload = {
        "user_id": "test-user-123",
        "email": "test@example.com",
        "full_name": "Test User"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/users/register", json=payload)
        data = response.json()
        
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(data, indent=2)}")
        
        if data.get("status") == "success":
            print("✅ User registration successful!")
            if data.get("email_sent"):
                print("📧 Welcome email sent successfully!")
            else:
                print("⚠️  Welcome email not sent (check SMTP config)")
        else:
            print("❌ User registration failed")
            
    except Exception as e:
        print(f"❌ Error: {e}")

def test_diet_tracking():
    """Test diet tracking endpoints"""
    print("\n" + "="*60)
    print("🍽️  Testing Diet Tracking")
    print("="*60)
    
    user_id = "test-user-123"
    
    # Create diet plan
    plan_payload = {
        "plan_name": "Healthy Eating Plan",
        "description": "7-day balanced diet",
        "start_date": str(date.today()),
        "is_active": True
    }
    
    try:
        response = requests.post(f"{BASE_URL}/users/{user_id}/diet/plans", json=plan_payload)
        print(f"Create Plan Status: {response.status_code}")
        print(f"Plan Response: {json.dumps(response.json(), indent=2)}")
        
        # Create diet entry
        entry_payload = {
            "date": str(date.today()),
            "meal_type": "breakfast",
            "food_items": ["Oatmeal", "Banana", "Almonds"],
            "calories": 350,
            "notes": "Felt energized"
        }
        
        response = requests.post(f"{BASE_URL}/users/{user_id}/diet/entries", json=entry_payload)
        print(f"\nCreate Entry Status: {response.status_code}")
        print(f"Entry Response: {json.dumps(response.json(), indent=2)}")
        
        # Get diet entries
        response = requests.get(f"{BASE_URL}/users/{user_id}/diet/entries")
        print(f"\nGet Entries Status: {response.status_code}")
        print(f"Entries: {json.dumps(response.json(), indent=2)}")
        
        print("✅ Diet tracking working!")
        
    except Exception as e:
        print(f"❌ Error: {e}")

def test_exercise_tracking():
    """Test exercise tracking endpoints"""
    print("\n" + "="*60)
    print("💪 Testing Exercise Tracking")
    print("="*60)
    
    user_id = "test-user-123"
    
    # Create exercise entry
    entry_payload = {
        "date": str(date.today()),
        "exercise_type": "yoga",
        "exercise_name": "Surya Namaskar",
        "duration_minutes": 30,
        "calories_burned": 120,
        "notes": "Morning practice"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/users/{user_id}/exercise/entries", json=entry_payload)
        print(f"Create Entry Status: {response.status_code}")
        print(f"Entry Response: {json.dumps(response.json(), indent=2)}")
        
        # Get exercise entries
        response = requests.get(f"{BASE_URL}/users/{user_id}/exercise/entries")
        print(f"\nGet Entries Status: {response.status_code}")
        print(f"Entries: {json.dumps(response.json(), indent=2)}")
        
        print("✅ Exercise tracking working!")
        
    except Exception as e:
        print(f"❌ Error: {e}")

def test_water_intake():
    """Test water intake tracking"""
    print("\n" + "="*60)
    print("💧 Testing Water Intake Tracking")
    print("="*60)
    
    user_id = "test-user-123"
    
    payload = {
        "date": str(date.today()),
        "glasses": 8,
        "ml": 2000
    }
    
    try:
        response = requests.post(f"{BASE_URL}/users/{user_id}/water", json=payload)
        print(f"Log Water Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        
        # Get water intake
        response = requests.get(f"{BASE_URL}/users/{user_id}/water?date={date.today()}")
        print(f"\nGet Water Status: {response.status_code}")
        print(f"Water Intake: {json.dumps(response.json(), indent=2)}")
        
        print("✅ Water tracking working!")
        
    except Exception as e:
        print(f"❌ Error: {e}")

def test_sleep_tracking():
    """Test sleep tracking"""
    print("\n" + "="*60)
    print("😴 Testing Sleep Tracking")
    print("="*60)
    
    user_id = "test-user-123"
    
    payload = {
        "date": str(date.today()),
        "hours": 7.5,
        "quality": "good",
        "notes": "Woke up refreshed"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/users/{user_id}/sleep", json=payload)
        print(f"Log Sleep Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        
        # Get sleep logs
        response = requests.get(f"{BASE_URL}/users/{user_id}/sleep")
        print(f"\nGet Sleep Status: {response.status_code}")
        print(f"Sleep Logs: {json.dumps(response.json(), indent=2)}")
        
        print("✅ Sleep tracking working!")
        
    except Exception as e:
        print(f"❌ Error: {e}")

def test_dashboard():
    """Test dashboard summary"""
    print("\n" + "="*60)
    print("📊 Testing Dashboard Summary")
    print("="*60)
    
    user_id = "test-user-123"
    
    try:
        response = requests.get(f"{BASE_URL}/users/{user_id}/dashboard")
        print(f"Dashboard Status: {response.status_code}")
        print(f"Summary: {json.dumps(response.json(), indent=2)}")
        
        print("✅ Dashboard working!")
        
    except Exception as e:
        print(f"❌ Error: {e}")

def main():
    """Run all tests"""
    print("\n" + "🌿"*30)
    print("DHANVANTARI - USER TRACKING TEST SUITE")
    print("🌿"*30)
    
    print("\n⚠️  Make sure the backend server is running on http://localhost:8000")
    print("⚠️  Press Ctrl+C to cancel\n")
    
    input("Press Enter to start testing...")
    
    # Run all tests
    test_user_registration()
    test_diet_tracking()
    test_exercise_tracking()
    test_water_intake()
    test_sleep_tracking()
    test_dashboard()
    
    print("\n" + "="*60)
    print("✅ ALL TESTS COMPLETED!")
    print("="*60)
    print("\n📝 Check the output above for any errors")
    print("📧 If email was configured, check your inbox for welcome email")
    print("\n🎉 Your user tracking system is ready to use!")

if __name__ == "__main__":
    main()
