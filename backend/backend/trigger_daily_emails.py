import requests
import sys

# Configuration
BACKEND_URL = "http://127.0.0.1:8000"
ADMIN_KEY = "dhanvantari_admin_secret"

def trigger_updates():
    print("🚀 Triggering Daily Wellness Updates...")
    try:
        url = f"{BACKEND_URL}/api/v1/notifications/trigger-daily-updates"
        response = requests.post(url, params={"admin_key": ADMIN_KEY})
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Success! Report Summary:")
            print(f"   - Total Users: {result['total']}")
            print(f"   - Emails Sent: {result['sent']}")
            print(f"   - Failed: {result['failed']}")
            
            if result['errors']:
                print("\n⚠️ Errors encountered:")
                for err in result['errors']:
                    print(f"   - {err}")
        else:
            print(f"❌ Failed (Status {response.status_code}): {response.text}")

    except requests.exceptions.ConnectionError:
        print("❌ Error: Could not connect to backend server. Is 'python main.py' running?")
    except Exception as e:
        print(f"❌ Unexpected Error: {e}")

if __name__ == "__main__":
    trigger_updates()
