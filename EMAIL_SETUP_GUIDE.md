# 📧 Email Configuration Guide

## Why You Didn't Receive an Email

The welcome email system requires **SMTP (email server) configuration**. Currently, your `.env` file doesn't have the SMTP credentials, so emails cannot be sent.

---

## 🔧 How to Fix This

### Option 1: Configure Gmail SMTP (Recommended)

#### Step 1: Enable 2-Factor Authentication on Gmail
1. Go to your Google Account: https://myaccount.google.com
2. Click **Security** in the left menu
3. Enable **2-Step Verification** if not already enabled

#### Step 2: Generate App Password
1. Go to: https://myaccount.google.com/apppasswords
2. Select app: **Mail**
3. Select device: **Windows Computer** (or Other)
4. Click **Generate**
5. Copy the 16-character password (format: `xxxx xxxx xxxx xxxx`)

#### Step 3: Add to .env File

Open `backend/backend/.env` and add these lines:

```env
# Existing lines (keep these)
VITE_SUPABASE_PROJECT_ID="doibwdfqicxbzxglbinf"
VITE_SUPABASE_PUBLISHABLE_KEY="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
VITE_SUPABASE_URL="https://doibwdfqicxbzxglbinf.supabase.co"
VITE_BACKEND_URL="http://localhost:8000"

# Add these NEW lines for email
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=xxxx xxxx xxxx xxxx
```

**Replace:**
- `your-email@gmail.com` with your actual Gmail address
- `xxxx xxxx xxxx xxxx` with the App Password you generated

#### Step 4: Restart Backend Server

The backend needs to reload the new environment variables:

1. Stop the backend (Ctrl+C in the terminal running `python main.py`)
2. Start it again: `python main.py`

---

### Option 2: Use Other Email Providers

#### **Outlook/Hotmail:**
```env
SMTP_HOST=smtp-mail.outlook.com
SMTP_PORT=587
SMTP_USER=your-email@outlook.com
SMTP_PASSWORD=your-password
```

#### **Yahoo Mail:**
```env
SMTP_HOST=smtp.mail.yahoo.com
SMTP_PORT=587
SMTP_USER=your-email@yahoo.com
SMTP_PASSWORD=your-app-password
```

#### **Custom SMTP Server:**
```env
SMTP_HOST=your-smtp-server.com
SMTP_PORT=587
SMTP_USER=your-username
SMTP_PASSWORD=your-password
```

---

## 🧪 Test Email Configuration

After configuring SMTP, test it:

### Method 1: Use Test Script

```bash
cd backend/backend
python test_tracking.py
```

This will test user registration and show if email was sent.

### Method 2: Register a New User

1. Go to: http://localhost:5173/signup
2. Register with a **different email** (or use a test email)
3. Check your inbox for the welcome email
4. Check backend console for confirmation

### Method 3: Manual API Test

```bash
curl -X POST http://localhost:8000/api/v1/users/register \
  -H "Content-Type: application/json" \
  -d "{\"user_id\":\"test-456\",\"email\":\"your-email@gmail.com\",\"full_name\":\"Test User\"}"
```

Check the response - it should show `"email_sent": true`

---

## 🔍 Troubleshooting

### Email Still Not Sending?

#### 1. Check Backend Logs
Look for these messages in the terminal running `python main.py`:
- ✅ `Successfully sent welcome email to user@example.com`
- ❌ `Failed to send welcome email: [error message]`
- ⚠️ `Warning: SMTP credentials not set. Skipping welcome email.`

#### 2. Common Issues

**"Authentication failed"**
- ✅ Make sure you're using an **App Password**, not your regular Gmail password
- ✅ Verify 2-Factor Authentication is enabled

**"Connection refused"**
- ✅ Check SMTP_HOST and SMTP_PORT are correct
- ✅ Check your firewall/antivirus isn't blocking port 587

**"Username and Password not accepted"**
- ✅ Remove spaces from the App Password in .env file
- ✅ Make sure email address is correct

**"Less secure app access"**
- ✅ Gmail no longer supports this - use App Passwords instead

#### 3. Enable Debug Logging

Temporarily add this to see detailed SMTP logs:

In `backend/backend/services/email_service.py`, modify the `send_welcome_email` method:

```python
# Add after line 60
import logging
logging.basicConfig(level=logging.DEBUG)
```

---

## 📧 Email Behavior

### When Emails Are Sent:

1. **User Registration (Signup)** ✅
   - Trigger: New user signs up
   - Email: Welcome email with features & tips
   - Automatic: Yes

2. **Login** ❌
   - Trigger: User logs in
   - Email: None (by design)
   - Note: Login doesn't send emails to avoid spam

### Want Login Notifications?

If you want to send an email when users log in, I can add that feature. It would send a security notification like:

```
Subject: New Login to Your Dhanvantari Account

Hi [Name],

We noticed a new login to your account:
- Time: [timestamp]
- Location: [IP/location]

If this wasn't you, please secure your account immediately.
```

Let me know if you want this feature!

---

## ✅ Quick Checklist

- [ ] Gmail 2-Factor Authentication enabled
- [ ] App Password generated
- [ ] SMTP credentials added to `.env`
- [ ] Backend server restarted
- [ ] Test registration performed
- [ ] Email received in inbox
- [ ] Check spam folder if not in inbox

---

## 🎯 Expected Result

After configuration, when a user registers:

1. **Backend console shows:**
   ```
   ✅ Successfully sent welcome email to user@example.com
   ```

2. **API response includes:**
   ```json
   {
     "status": "success",
     "email_sent": true,
     "user": { ... }
   }
   ```

3. **User receives email** with:
   - Subject: "Welcome to Dhanvantari - Your Journey to Holistic Health Begins! 🌿"
   - Beautiful HTML design
   - Personalized content
   - Health tips

---

## 💡 Alternative: Skip Email for Development

If you don't want to configure email right now:

**The app works perfectly fine without email!**

- ✅ Users can still register
- ✅ All tracking features work
- ✅ Dashboard works
- ⚠️ Just no welcome email sent

The email is a **nice-to-have feature**, not required for core functionality.

---

## 📞 Need Help?

If you're still having issues:

1. Share the error message from backend console
2. Confirm SMTP settings are in `.env`
3. Check if backend was restarted after adding SMTP settings
4. Try with a different email provider

---

**Ready to send emails! 📧**
