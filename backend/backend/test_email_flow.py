import requests
import datetime

BACKEND_URL = "http://127.0.0.1:8000/api/v1"
ADMIN_KEY = "dhanvantari_admin_secret"

# Test Data
TEST_USER = {
    "user_id": "test_user_001",
    "email": "ramsainandyal99@gmail.com",  # Replace with user's email if possible, or use a temp one
    "full_name": "Test User"
}

def run_test():
    print("🧪 Starting Email System Test...")
    
    # 1. Register User
    print(f"\n1. Registering User: {TEST_USER['email']}...")
    try:
        resp = requests.post(f"{BACKEND_URL}/users/register", json=TEST_USER)
        if resp.status_code == 200:
            print("   ✅ User registered successfully.")
        else:
            print(f"   ⚠️ Registration FAILED: {resp.status_code}")
            print(f"   Response: {resp.text}")
            return
            
        # Verify User Exists
        print(f"   🔍 Verifying user {TEST_USER['user_id']} in DB...")
        profile_resp = requests.get(f"{BACKEND_URL}/users/{TEST_USER['user_id']}/profile")
        if profile_resp.status_code == 200:
             print("   ✅ User verified in DB.")
        else:
             print(f"   ❌ User NOT FOUND in DB after registration! Status: {profile_resp.status_code}")
             print(f"   Response: {profile_resp.text}")
             return

    except Exception as e:
        print(f"   ❌ Connection failed: {e}")
        return

    # 2. Add some data (Water)
    print("\n2. Logging Water Intake...")
    water_data = {
        "user_id": TEST_USER["user_id"],
        "date": datetime.date.today().isoformat(),
        "glasses": 5
    }
    requests.post(f"{BACKEND_URL}/users/{TEST_USER['user_id']}/water", json=water_data)
    print("   ✅ Water data logged.")

    # 3. Trigger Email
    print("\n3. Triggering Daily Update Email...")
    trigger_url = f"{BACKEND_URL}/notifications/trigger-daily-updates"
    resp = requests.post(trigger_url, params={"admin_key": ADMIN_KEY})
    
    if resp.status_code == 200:
        result = resp.json()
        print(f"   ✅ Trigger Response: {result}")
        if result['failed'] > 0:
             print(f"   ❌ Email Sending Failed! Error details: {result['errors']}")
             print("   👉 Please check your 'backend/backend/.env' file credentials.")
        elif result['sent'] > 0:
             print(f"   🎉 SUCCESS! Email sent to {TEST_USER['email']}")
             print("   👉 Please check your inbox (and spam folder).")
        else:
             print("   ⚠️ No emails sent (Unknown reason).")
    else:
        print(f"   ❌ Trigger failed: {resp.status_code} - {resp.text}")

if __name__ == "__main__":
    # Ask for email to test with
    print("To verify the email system, we need to register a temporary user.")
    print("We will use the email configured in your .env if available, or 'kanojkumar2001@gmail.com' as default.")
    
    run_test()
