# 📧 Email System - Complete Guide

## 🔍 Why You Didn't Receive an Email

### The Issue:
**SMTP (email server) credentials are not configured** in your `.env` file.

### Current Status:
- ✅ Email code is implemented and working
- ❌ SMTP credentials are missing
- ⚠️ Backend cannot send emails without SMTP setup

---

## 📨 How Email Works in Your App

### 1. **Welcome Email** (On Signup)
When a user **registers** (signs up for the first time):
- ✅ User profile is created
- ✅ Welcome email is sent automatically
- ✅ Email includes: greeting, features, health tips

### 2. **Login Notification** (On Login) - NEW!
When a user **logs in**:
- ✅ Security notification email sent (optional)
- ✅ Email includes: login time, IP address, security tips
- ⚠️ Currently disabled by default (to avoid spam)

### 3. **No Email on Login** (Current Behavior)
- Login does NOT send emails by default
- This is intentional to avoid spamming users
- You can enable login notifications if needed

---

## 🔧 How to Fix (Enable Emails)

### Step 1: Get Gmail App Password

1. **Enable 2-Factor Authentication:**
   - Go to: https://myaccount.google.com/security
   - Enable **2-Step Verification**

2. **Generate App Password:**
   - Go to: https://myaccount.google.com/apppasswords
   - Select: **Mail** → **Windows Computer**
   - Click **Generate**
   - Copy the 16-character password (format: `xxxx xxxx xxxx xxxx`)

### Step 2: Update .env File

Open `backend/backend/.env` and add these lines at the end:

```env
# Email Configuration
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=xxxx xxxx xxxx xxxx
```

**Replace:**
- `your-email@gmail.com` → Your actual Gmail address
- `xxxx xxxx xxxx xxxx` → The App Password you generated

### Step 3: Restart Backend

Stop and restart the backend server:

```bash
# Press Ctrl+C to stop
# Then restart:
cd backend/backend
python main.py
```

---

## 🧪 Test Email System

### Method 1: Register a New User

1. Go to: http://localhost:5173/signup
2. Register with a **new email** (or test email)
3. Check your inbox for welcome email
4. Check backend console for confirmation

### Method 2: Use Test Script

```bash
cd backend/backend
python test_tracking.py
```

### Method 3: Check Backend Logs

Look for these messages:
- ✅ `Successfully sent welcome email to user@example.com`
- ❌ `Failed to send welcome email: [error]`
- ⚠️ `Warning: SMTP credentials not set`

---

## 📊 Email Behavior Summary

| Event | Email Sent? | Email Type | When |
|-------|-------------|------------|------|
| **User Signup** | ✅ Yes | Welcome Email | Immediately on registration |
| **User Login** | ❌ No | None | By default (to avoid spam) |
| **Login (Optional)** | ⚠️ Optional | Security Alert | If enabled |

---

## 🎯 What Happens After Configuration

### On Signup:
1. User fills registration form
2. Backend creates user profile
3. **Welcome email sent automatically** ✅
4. User receives beautiful HTML email
5. Backend logs: `✅ Successfully sent welcome email`

### On Login (Current):
1. User logs in
2. Session created
3. **No email sent** (by design)
4. User redirected to app

### On Login (If You Enable Notifications):
1. User logs in
2. Session created
3. **Security email sent** ✅
4. User receives login notification
5. Backend logs: `✅ Successfully sent login notification`

---

## 🔐 Enable Login Notifications (Optional)

If you want to send emails when users log in:

### Add Endpoint to main.py:

```python
from fastapi import Request

class LoginRequest(BaseModel):
    email: str
    user_name: str

@app.post("/api/v1/users/login-notify")
async def notify_login(request: LoginRequest, req: Request):
    """Send login notification email"""
    client_ip = req.client.host
    
    email_sent = email_service.send_login_notification(
        to_email=request.email,
        user_name=request.user_name,
        ip_address=client_ip
    )
    
    return {
        "status": "success",
        "email_sent": email_sent
    }
```

### Call from Login Page:

In `src/pages/auth/Login.tsx`, after successful login:

```typescript
// After login success
try {
    await fetch('http://localhost:8000/api/v1/users/login-notify', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            email: formData.email,
            user_name: user.name
        })
    });
} catch (error) {
    console.warn('Login notification failed:', error);
}
```

---

## 🆘 Troubleshooting

### "Email not received"

**Check 1: SMTP Configured?**
```bash
cd backend/backend
python -c "import os; from dotenv import load_dotenv; load_dotenv(); print('SMTP_USER:', os.getenv('SMTP_USER', 'NOT SET'))"
```

**Check 2: Backend Restarted?**
- Stop backend (Ctrl+C)
- Start again: `python main.py`

**Check 3: Spam Folder?**
- Check your spam/junk folder
- Mark as "Not Spam" if found

**Check 4: Backend Logs?**
- Look for email status messages
- Check for error messages

### "Authentication failed"

- ✅ Use **App Password**, not regular password
- ✅ Enable 2-Factor Authentication first
- ✅ Remove spaces from password in .env

### "Connection refused"

- ✅ Check SMTP_HOST: `smtp.gmail.com`
- ✅ Check SMTP_PORT: `587`
- ✅ Check firewall/antivirus

---

## 📧 Email Templates

### Welcome Email Preview:
```
Subject: Welcome to Dhanvantari - Your Journey to Holistic Health Begins! 🌿

Namaste, [User Name]! 🙏

Welcome to Dhanvantari - your personalized guide to holistic wellness...

✨ What You Can Do:
🍃 Track Your Diet
🏃 Monitor Exercise
💊 Medicine Scanner
🔍 Visual Diagnosis
💬 AI Health Assistant
📊 Health Metrics

[Start Your Wellness Journey →]
```

### Login Notification Preview:
```
Subject: 🔐 New Login to Your Dhanvantari Account

Hi [User Name],

We detected a new login to your Dhanvantari account.

Login Details:
- Time: February 4, 2026 at 11:51 PM
- IP Address: 127.0.0.1
- Device: Web Browser

⚠️ Wasn't You?
If you didn't log in, please secure your account immediately.

[Review Account Settings →]
```

---

## ✅ Quick Checklist

- [ ] Gmail 2-Factor Authentication enabled
- [ ] App Password generated
- [ ] SMTP credentials added to `.env`
- [ ] Backend server restarted
- [ ] Test registration performed
- [ ] Email received (check spam folder)
- [ ] Backend logs checked

---

## 💡 Important Notes

### Email is Optional!
- ✅ App works perfectly without email
- ✅ Users can still register and use all features
- ✅ Email is a "nice-to-have" enhancement

### When to Use Email:
- ✅ **Production** - Always enable for better UX
- ⚠️ **Development** - Optional, can skip for testing
- ✅ **Demo** - Enable to showcase features

### Privacy & Security:
- ✅ Emails are sent securely via TLS
- ✅ No passwords stored in emails
- ✅ Users can opt-out if needed

---

## 📚 Related Documentation

- **`EMAIL_SETUP_GUIDE.md`** - Detailed setup instructions
- **`IMPLEMENTATION_SUMMARY.md`** - Complete feature overview
- **`USER_TRACKING_GUIDE.md`** - API documentation

---

## 🎯 Summary

### Current Situation:
- ❌ SMTP not configured → No emails sent
- ✅ Code is ready → Just needs configuration
- ✅ App works fine → Email is optional

### To Enable Emails:
1. Get Gmail App Password
2. Add to `.env` file
3. Restart backend
4. Test registration

### Expected Result:
- ✅ Welcome email on signup
- ✅ Beautiful HTML design
- ✅ Professional appearance
- ✅ Better user engagement

---

**Ready to send emails! Configure SMTP and test it out! 📧**
