# 🚨 URGENT: Email Not Working - Fix Guide

## ✅ I've Added SMTP Template to Your .env File

The file `backend/backend/.env` now has SMTP configuration template, but you need to **replace the placeholder values with your actual Gmail credentials**.

---

## 📋 **Step-by-Step Fix**

### **Step 1: Get Gmail App Password**

1. **Go to Google Account:**
   - Visit: https://myaccount.google.com/apppasswords
   - Sign in with your Gmail account

2. **Enable 2-Factor Authentication (if not already):**
   - If you see "2-Step Verification is off", click to enable it first
   - Follow the setup process

3. **Generate App Password:**
   - App: Select **"Mail"**
   - Device: Select **"Windows Computer"** or **"Other"**
   - Click **"Generate"**
   - You'll see a 16-character password like: `abcd efgh ijkl mnop`
   - **Copy this password** (you won't see it again!)

### **Step 2: Update .env File**

Open the file: `backend/backend/.env`

**Replace these two lines:**
```env
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password-here
```

**With your actual credentials:**
```env
SMTP_USER=youractual@gmail.com
SMTP_PASSWORD=abcd efgh ijkl mnop
```

**Example:**
```env
SMTP_USER=john.doe@gmail.com
SMTP_PASSWORD=abcd efgh ijkl mnop
```

⚠️ **Important:**
- Use your **actual Gmail address**
- Use the **App Password** (not your regular Gmail password)
- Keep the spaces in the App Password (or remove them, both work)

### **Step 3: Restart Backend Server**

The backend needs to reload the new configuration:

1. **Stop the backend:**
   - Go to the terminal running `python main.py`
   - Press `Ctrl + C`

2. **Start it again:**
   ```bash
   python main.py
   ```

3. **Wait for it to fully start** (you'll see "Uvicorn running on...")

### **Step 4: Test Email**

1. **Register a NEW user:**
   - Go to: http://localhost:5173/signup
   - Use a **different email** than before (or a test email)
   - Fill in the form and submit

2. **Check backend console:**
   - Look for: `✅ Successfully sent welcome email to user@example.com`
   - OR: `❌ Failed to send welcome email: [error message]`

3. **Check your email inbox:**
   - Check inbox for welcome email
   - Check spam/junk folder if not in inbox
   - Subject: "Welcome to Dhanvantari - Your Journey to Holistic Health Begins! 🌿"

---

## 🔍 **Troubleshooting**

### **If you see: "Warning: SMTP credentials not set"**
- ✅ Make sure you edited `backend/backend/.env` (not the root `.env`)
- ✅ Make sure you replaced `your-email@gmail.com` with your actual email
- ✅ Make sure you replaced `your-app-password-here` with the App Password
- ✅ Restart the backend server

### **If you see: "Authentication failed"**
- ❌ You're using your regular Gmail password (wrong!)
- ✅ Use the **App Password** from Google Account settings
- ✅ Make sure 2-Factor Authentication is enabled
- ✅ Generate a new App Password if needed

### **If you see: "Connection refused"**
- ✅ Check SMTP_HOST is: `smtp.gmail.com`
- ✅ Check SMTP_PORT is: `587`
- ✅ Check your firewall/antivirus isn't blocking port 587

### **If email still not received:**
- ✅ Check spam/junk folder
- ✅ Try with a different email address
- ✅ Check backend console for error messages
- ✅ Make sure backend was restarted after editing .env

---

## 📧 **Current .env File Location**

```
d:\QIS-College-pro\DHANVANTRI-main\backend\backend\.env
```

**What it should look like after editing:**
```env
VITE_SUPABASE_PROJECT_ID="doibwdfqicxbzxglbinf"
VITE_SUPABASE_PUBLISHABLE_KEY="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
VITE_SUPABASE_URL="https://doibwdfqicxbzxglbinf.supabase.co"
VITE_BACKEND_URL="http://localhost:8000"

# Email Configuration (SMTP)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=youractual@gmail.com
SMTP_PASSWORD=abcd efgh ijkl mnop
```

---

## ✅ **Checklist**

- [ ] Opened https://myaccount.google.com/apppasswords
- [ ] Generated App Password
- [ ] Copied the 16-character password
- [ ] Edited `backend/backend/.env`
- [ ] Replaced `SMTP_USER` with actual Gmail
- [ ] Replaced `SMTP_PASSWORD` with App Password
- [ ] Saved the .env file
- [ ] Stopped backend (Ctrl+C)
- [ ] Started backend (`python main.py`)
- [ ] Registered a new user
- [ ] Checked backend console for success/error
- [ ] Checked email inbox (and spam folder)

---

## 🎯 **Expected Result**

### **Backend Console:**
```
✅ Successfully sent welcome email to user@example.com
```

### **Email Inbox:**
```
From: Your Gmail
Subject: Welcome to Dhanvantari - Your Journey to Holistic Health Begins! 🌿

Namaste, [Your Name]! 🙏

Welcome to Dhanvantari - your personalized guide to holistic wellness...
```

---

## 💡 **Quick Test Command**

After configuring, test if SMTP is loaded:

```bash
cd backend/backend
python -c "import os; from dotenv import load_dotenv; load_dotenv(); print('SMTP_USER:', os.getenv('SMTP_USER')); print('SMTP_PASSWORD:', 'SET' if os.getenv('SMTP_PASSWORD') else 'NOT SET')"
```

Should show:
```
SMTP_USER: youractual@gmail.com
SMTP_PASSWORD: SET
```

---

## 🆘 **Still Not Working?**

Share the error message from the backend console and I'll help you fix it!

Common errors:
- `Authentication failed` → Wrong password, use App Password
- `Connection refused` → Firewall blocking, check port 587
- `SMTP credentials not set` → .env not loaded, restart backend

---

**Follow these steps carefully and you'll receive the welcome email! 📧**
