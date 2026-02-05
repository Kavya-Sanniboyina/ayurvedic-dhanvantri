import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Force UTF-8 for Windows console
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Load environment variables (Local)
load_dotenv()

# Load from root .env
# Project structure: DHANVANTRI-main/.env
# Script location: DHANVANTRI-main/backend/backend/send_direct_test.py
root_env_path = Path(__file__).resolve().parent.parent.parent / ".env"
print(f"[DEBUG] Checking for root .env at: {root_env_path}")
if root_env_path.exists():
    print(f"[DEBUG] Loading root .env found at: {root_env_path}")
    load_dotenv(dotenv_path=root_env_path, override=True)
else:
    print(f"[DEBUG] Root .env NOT found at {root_env_path}")

from services.email_service import EmailService

def send_direct_test(target_email):
    print(f"--- Initializing Direct Email Test ---")
    print(f"Target: {target_email}")
    
    # Initialize the Email Service
    service = EmailService()
    
    print(f"SMTP User: {service.smtp_user}")
    
    if not service.smtp_user or "your-email" in service.smtp_user:
        print("ERROR: SMTP credentials not correctly loaded from .env")
        return

    # Test 1: Welcome Email
    print("\n[Action] Sending Welcome Email...")
    welcome_success = service.send_welcome_email(
        to_email=target_email,
        user_name="Ramsai"
    )
    
    if welcome_success:
        print("   SUCCESS: Welcome Email sent.")
    else:
        print("   FAILED: Welcome Email.")

    # Test 2: Login Alert
    print("\n[Action] Sending Security Login Alert...")
    login_success = service.send_login_notification(
        to_email=target_email,
        user_name="Ramsai",
        ip_address="1.2.3.4"
    )
    
    if login_success:
        print("   SUCCESS: Security Alert sent.")
    else:
        print("   FAILED: Security Alert.")

    print("\nDone. Please check ramsainandyal99@gmail.com inbox.")

if __name__ == "__main__":
    target = "ramsainandyal99@gmail.com"
    send_direct_test(target)
