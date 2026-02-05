# 📧 Email Notification System - Complete Guide

## 🎉 New Feature: Send Updates to Registered Users!

I've implemented a comprehensive email notification system that allows you to send various types of updates to your registered users.

---

## ✨ **Available Email Types**

### 1. **Daily & Weekly Health Summary** 📊
Automatically send users their daily or weekly health progress including:
- Diet tracking stats (meals logged, total calories)
- Exercise summary (sessions, minutes, calories burned)
- Water intake average
- Sleep hours average

### 2. **Goal Achievement** 🏆
Celebrate user milestones with congratulatory emails when they:
- Complete a fitness goal
- Reach a weight target
- Maintain a streak
- Achieve any custom goal

### 3. **Health Reminders** 💧
Send gentle reminders for:
- Water intake
- Exercise
- Sleep
- Meditation
- Diet logging

### 4. **Custom Updates** 📢
Send any custom announcement or update to:
- A specific user
- All registered users

---

## 🚀 **How to Use**

### **1. Send Daily Wellness Update (All Users)**

**Using the included script (Recommended):**
```bash
python backend/trigger_daily_emails.py
```

**Using cURL:**
```bash
curl -X POST "http://localhost:8000/api/v1/notifications/trigger-daily-updates?admin_key=dhanvantari_admin_secret"
```

**Response:**
```json
{
    "total": 5,
    "sent": 5,
    "failed": 0,
    "errors": []
}
```

### **2. Send Weekly Summary to a User**

```bash
curl -X POST http://localhost:8000/api/v1/users/USER_ID/send-weekly-summary
```

**Example:**
```bash
curl -X POST http://localhost:8000/api/v1/users/test-123/send-weekly-summary
```

**Response:**
```json
{
  "status": "success",
  "email_sent": true,
  "message": "Weekly summary email sent"
}
```

---

### **2. Send Weekly Summary to ALL Users**

```bash
curl -X POST http://localhost:8000/api/v1/users/send-weekly-summary-all
```

**Response:**
```json
{
  "status": "success",
  "total_users": 10,
  "sent": 9,
  "failed": 1
}
```

---

### **3. Send Goal Achievement Email**

```bash
curl -X POST http://localhost:8000/api/v1/users/USER_ID/send-goal-achievement \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "test-123",
    "goal_name": "7-Day Exercise Streak",
    "achievement_details": "You completed 7 consecutive days of exercise! Your dedication is inspiring. Keep up the amazing work!"
  }'
```

**Response:**
```json
{
  "status": "success",
  "email_sent": true,
  "message": "Goal achievement email sent"
}
```

---

### **4. Send Health Reminder**

```bash
curl -X POST http://localhost:8000/api/v1/users/USER_ID/send-health-reminder \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "test-123",
    "reminder_type": "water",
    "message": "Don'\''t forget to stay hydrated! Aim for 8 glasses of water today. Your body will thank you! 💧"
  }'
```

**Reminder Types:**
- `water` - Water intake reminder
- `exercise` - Exercise reminder
- `sleep` - Sleep reminder
- `diet` - Diet logging reminder
- `meditation` - Meditation reminder

---

### **5. Send Custom Update**

**To a specific user:**
```bash
curl -X POST http://localhost:8000/api/v1/users/send-custom-update \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "test-123",
    "subject": "New Feature: Meal Planning",
    "message": "We'\''re excited to announce our new meal planning feature! You can now create custom meal plans tailored to your dietary preferences and health goals.",
    "cta_text": "Try It Now",
    "cta_link": "http://localhost:5173/app/meal-planner"
  }'
```

**To ALL users:**
```bash
curl -X POST http://localhost:8000/api/v1/users/send-custom-update \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "all",
    "subject": "Platform Update",
    "message": "We'\''ve added exciting new features to help you on your wellness journey! Check out the new dashboard, improved tracking, and personalized recommendations.",
    "cta_text": "Explore Now",
    "cta_link": "http://localhost:5173/app"
  }'
```

---

## 📊 **API Endpoints Summary**

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/v1/notifications/trigger-daily-updates` | POST | Send daily wellness report to all users |
| `/api/v1/users/{user_id}/send-weekly-summary` | POST | Send weekly summary to one user |
| `/api/v1/users/send-weekly-summary-all` | POST | Send weekly summary to all users |
| `/api/v1/users/{user_id}/send-goal-achievement` | POST | Send goal achievement email |
| `/api/v1/users/{user_id}/send-health-reminder` | POST | Send health reminder |
| `/api/v1/users/send-custom-update` | POST | Send custom update (one or all) |

---

## 💡 **Use Cases**

### **Weekly Engagement**
Send weekly summaries every Sunday to keep users engaged:
```bash
# Run this as a cron job every Sunday
curl -X POST http://localhost:8000/api/v1/users/send-weekly-summary-all
```

### **Milestone Celebrations**
When a user achieves a goal in your app:
```javascript
// In your frontend after goal completion
await fetch(`http://localhost:8000/api/v1/users/${userId}/send-goal-achievement`, {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    user_id: userId,
    goal_name: "30-Day Yoga Challenge",
    achievement_details: "Congratulations on completing the 30-day yoga challenge!"
  })
});
```

### **Daily Reminders**
Send daily health reminders:
```bash
# Morning water reminder
curl -X POST http://localhost:8000/api/v1/users/USER_ID/send-health-reminder \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "test-123",
    "reminder_type": "water",
    "message": "Good morning! Start your day with a glass of water. 💧"
  }'
```

### **Product Announcements**
Announce new features to all users:
```bash
curl -X POST http://localhost:8000/api/v1/users/send-custom-update \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "all",
    "subject": "Introducing AI Health Coach",
    "message": "Meet your new AI-powered health coach! Get personalized recommendations based on your health data and goals.",
    "cta_text": "Meet Your Coach",
    "cta_link": "http://localhost:5173/app/ai-coach"
  }'
```

---

## 📧 **Email Templates**

### **Weekly Summary Email**
- **Subject:** 📊 Your Weekly Health Summary - [Date]
- **Content:**
  - Personalized greeting
  - Diet stats (meals, calories)
  - Exercise stats (sessions, minutes)
  - Water intake average
  - Sleep hours average
  - Motivational quote
  - CTA button to view full dashboard

### **Goal Achievement Email**
- **Subject:** 🎉 Congratulations! You Achieved: [Goal Name]
- **Content:**
  - Celebration message
  - Achievement details
  - Trophy emoji 🏆
  - Inspirational quote
  - CTA to set next goal

### **Health Reminder Email**
- **Subject:** 💧 Health Reminder: [Type]
- **Content:**
  - Friendly reminder message
  - Quick tip
  - CTA to track progress

### **Custom Update Email**
- **Subject:** 📢 [Your Subject]
- **Content:**
  - Your custom message
  - Optional CTA button
  - Professional footer

---

## ⚙️ **Configuration**

### **Prerequisites:**
1. SMTP configured in `backend/backend/.env`:
```env
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
```

2. Backend server running
3. Users registered in the system

### **Testing:**
```bash
# 1. Register a test user
curl -X POST http://localhost:8000/api/v1/users/register \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "test-123",
    "email": "your-email@gmail.com",
    "full_name": "Test User"
  }'

# 2. Add some tracking data
curl -X POST http://localhost:8000/api/v1/users/test-123/diet/entries \
  -H "Content-Type: application/json" \
  -d '{
    "date": "2026-02-05",
    "meal_type": "breakfast",
    "food_items": ["Oats", "Banana"],
    "calories": 350
  }'

# 3. Send weekly summary
curl -X POST http://localhost:8000/api/v1/users/test-123/send-weekly-summary

# 4. Check your email!
```

---

## 🎯 **Best Practices**

### **1. Timing**
- **Weekly Summaries:** Sunday evening or Monday morning
- **Reminders:** Morning (8-9 AM) for water/exercise, Evening (8-9 PM) for sleep
- **Announcements:** Mid-week (Tuesday-Thursday) for best engagement

### **2. Frequency**
- **Weekly Summaries:** Once per week
- **Reminders:** Daily (but not all types every day)
- **Announcements:** Only when necessary (avoid spam)

### **3. Personalization**
- Use user's actual name
- Include their real data
- Tailor messages to their goals

### **4. Testing**
- Always test with your own email first
- Check spam folder
- Verify all links work

---

## 🔧 **Automation Ideas**

### **Cron Jobs (Linux/Mac)**
```bash
# Add to crontab (crontab -e)

# Weekly summary every Sunday at 8 PM
0 20 * * 0 curl -X POST http://localhost:8000/api/v1/users/send-weekly-summary-all

# Daily water reminder at 9 AM
0 9 * * * curl -X POST http://localhost:8000/api/v1/users/USER_ID/send-health-reminder \
  -H "Content-Type: application/json" \
  -d '{"user_id":"USER_ID","reminder_type":"water","message":"Time to hydrate!"}'
```

### **Windows Task Scheduler**
Create a batch file `run_daily_updates.bat`:
```bat
@echo off
cd C:\path\to\project\backend\backend
python trigger_daily_emails.py
```
And schedule it to run daily at 8 PM.

### **Node.js Scheduler**

### **Node.js Scheduler**
```javascript
const cron = require('node-cron');

// Every Sunday at 8 PM
cron.schedule('0 20 * * 0', async () => {
  await fetch('http://localhost:8000/api/v1/users/send-weekly-summary-all', {
    method: 'POST'
  });
});
```

---

## 📈 **Monitoring**

### **Check Email Status**
Backend console will show:
```
✅ Successfully sent weekly summary to user@example.com
✅ Successfully sent goal achievement email to user@example.com
❌ Failed to send email: [error message]
```

### **Track Engagement**
- Monitor open rates (requires email service with tracking)
- Track CTA click-through rates
- Measure user retention after emails

---

## 🆘 **Troubleshooting**

### **Email not sending?**
- ✅ Check SMTP credentials in `.env`
- ✅ Verify backend is running
- ✅ Check backend console for errors
- ✅ Ensure user exists in database

### **Email in spam?**
- ✅ Mark as "Not Spam" first time
- ✅ Add sender to contacts
- ✅ Use professional email content

### **Wrong data in email?**
- ✅ Verify user has tracking data
- ✅ Check date ranges
- ✅ Ensure calculations are correct

---

## ✨ **Summary**

You now have a complete email notification system that can:
- ✅ Send weekly health summaries
- ✅ Celebrate user achievements
- ✅ Send health reminders
- ✅ Broadcast custom updates
- ✅ Target individual users or all users
- ✅ Include beautiful HTML templates
- ✅ Track success/failure

**Start engaging your users with personalized health updates! 📧🌿**

---

## 📚 **Related Documentation**

- `EMAIL_SETUP_GUIDE.md` - SMTP configuration
- `USER_TRACKING_GUIDE.md` - Tracking API documentation
- `IMPLEMENTATION_SUMMARY.md` - Complete feature overview

---

**Happy emailing! Keep your users engaged and motivated on their wellness journey! 🎉**
