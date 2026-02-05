# 🌿 User Tracking & Welcome Email - README

## Quick Overview

This implementation adds **user tracking features** and **welcome email functionality** to your Dhanvantari health application.

---

## 🎯 What Users Can Do

### 1. **Receive Welcome Email** 📧
When users sign up, they automatically receive a beautiful welcome email with:
- Personalized greeting
- Feature overview
- Health tips
- Call-to-action button

### 2. **Track Their Diet** 🍽️
- Create diet plans
- Log meals (breakfast, lunch, dinner, snacks)
- Track calories
- View diet history

### 3. **Track Exercise** 💪
- Create exercise plans
- Log workouts (yoga, cardio, strength, etc.)
- Track duration and calories burned
- View exercise history

### 4. **Monitor Water Intake** 💧
- Log daily water consumption
- Track glasses and milliliters
- See progress toward daily goal

### 5. **Log Sleep** 😴
- Record sleep hours
- Rate sleep quality
- Track sleep patterns

### 6. **Track Health Metrics** 📈
- Log weight
- Monitor blood pressure
- Track heart rate
- Record blood sugar

### 7. **View Dashboard** 📊
- Weekly summaries
- Progress tracking
- Goal monitoring

---

## 📂 File Structure

```
DHANVANTRI-main/
├── backend/backend/
│   ├── database.py                    # NEW - Database models
│   ├── main.py                        # MODIFIED - Added tracking endpoints
│   ├── test_tracking.py               # NEW - Test suite
│   └── services/
│       └── email_service.py           # MODIFIED - Added welcome email
│
├── src/
│   ├── services/
│   │   └── trackingService.ts         # NEW - Frontend API service
│   ├── components/
│   │   └── HealthTracker.tsx          # NEW - Tracking UI component
│   └── pages/auth/
│       └── Signup.tsx                 # MODIFIED - Email integration
│
└── Documentation/
    ├── IMPLEMENTATION_SUMMARY.md      # Complete overview
    ├── USER_TRACKING_GUIDE.md         # Detailed API docs
    ├── QUICK_SETUP.md                 # Setup instructions
    └── README_TRACKING.md             # This file
```

---

## 🚀 Quick Start

### 1. **Configure Email (Optional)**

Add to `backend/backend/.env`:
```env
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-gmail-app-password
```

### 2. **Test the Backend**

```bash
cd backend/backend
python test_tracking.py
```

### 3. **Try the Features**

1. Register a new user → Receive welcome email
2. Use HealthTracker component → Log health data
3. View dashboard → See your progress

---

## 📊 API Endpoints Summary

| Category | Method | Endpoint | Description |
|----------|--------|----------|-------------|
| **User** | POST | `/api/v1/users/register` | Register & send email |
| **Diet** | POST | `/api/v1/users/{id}/diet/entries` | Log meal |
| **Diet** | GET | `/api/v1/users/{id}/diet/entries` | Get meals |
| **Exercise** | POST | `/api/v1/users/{id}/exercise/entries` | Log workout |
| **Exercise** | GET | `/api/v1/users/{id}/exercise/entries` | Get workouts |
| **Water** | POST | `/api/v1/users/{id}/water` | Log water |
| **Sleep** | POST | `/api/v1/users/{id}/sleep` | Log sleep |
| **Metrics** | POST | `/api/v1/users/{id}/health-metrics` | Log metrics |
| **Dashboard** | GET | `/api/v1/users/{id}/dashboard` | Get summary |

---

## 💡 Usage Examples

### Register User & Send Welcome Email

```typescript
import { registerUser } from '@/services/trackingService';

const result = await registerUser(
    'user-123',
    'user@example.com',
    'John Doe'
);
// Welcome email sent automatically!
```

### Log a Meal

```typescript
import { createDietEntry } from '@/services/trackingService';

await createDietEntry(userId, {
    date: '2026-02-05',
    meal_type: 'breakfast',
    food_items: ['Oats', 'Banana', 'Almonds'],
    calories: 350
});
```

### Log Exercise

```typescript
import { createExerciseEntry } from '@/services/trackingService';

await createExerciseEntry(userId, {
    date: '2026-02-05',
    exercise_type: 'yoga',
    exercise_name: 'Surya Namaskar',
    duration_minutes: 30,
    calories_burned: 120
});
```

### Get Dashboard Summary

```typescript
import { getDashboardSummary } from '@/services/trackingService';

const { summary } = await getDashboardSummary(userId);
console.log(summary);
/*
{
    diet: { entries_this_week: 15, total_calories: 10500 },
    exercise: { sessions_this_week: 5, total_minutes: 180 },
    water: { today_glasses: 6, goal: 8 },
    sleep: { average_hours: 7.2, logs_this_week: 6 }
}
*/
```

---

## 🎨 UI Component

Use the pre-built `HealthTracker` component:

```typescript
import HealthTracker from '@/components/HealthTracker';

function App() {
    return <HealthTracker />;
}
```

Features:
- ✅ Beautiful dashboard with stat cards
- ✅ Tabbed interface for categories
- ✅ Forms for logging data
- ✅ Real-time updates
- ✅ Smooth animations

---

## ⚙️ Configuration

### Email Settings

| Variable | Description | Example |
|----------|-------------|---------|
| `SMTP_HOST` | SMTP server | `smtp.gmail.com` |
| `SMTP_PORT` | SMTP port | `587` |
| `SMTP_USER` | Email address | `your@gmail.com` |
| `SMTP_PASSWORD` | App password | `xxxx xxxx xxxx xxxx` |

### Backend Settings

- **Port:** 8000
- **Host:** 0.0.0.0
- **Reload:** Enabled
- **CORS:** Localhost allowed

---

## 🧪 Testing

### Automated Tests

```bash
cd backend/backend
python test_tracking.py
```

Tests all endpoints and shows results.

### Manual Testing

1. **Welcome Email:**
   - Register new user
   - Check email inbox
   - Verify email content

2. **Tracking:**
   - Use HealthTracker component
   - Log various data
   - Check dashboard

3. **API:**
   - Use cURL or Postman
   - Test each endpoint
   - Verify responses

---

## 📝 Important Notes

### Data Storage
- ⚠️ Currently using **in-memory storage**
- ⚠️ Data **lost on restart**
- ✅ For production: Migrate to **Supabase/PostgreSQL**

### Email Service
- ✅ Optional - app works without it
- ✅ Users still registered without email
- ✅ Configure SMTP for full functionality

### Authentication
- ⚠️ Currently using mock user IDs
- ✅ Integrate with Supabase auth
- ✅ Use real user IDs in production

---

## 🎯 Next Steps

### Immediate Actions:
1. [ ] Test the backend endpoints
2. [ ] Configure SMTP for emails
3. [ ] Try the HealthTracker component
4. [ ] Register a test user

### Short-term:
1. [ ] Add HealthTracker to navigation
2. [ ] Customize UI to match theme
3. [ ] Add data visualizations (charts)
4. [ ] Implement goal setting

### Long-term:
1. [ ] Migrate to database (Supabase)
2. [ ] Integrate real authentication
3. [ ] Add data export feature
4. [ ] Implement reminders
5. [ ] Add social features

---

## 📚 Documentation

| Document | Description |
|----------|-------------|
| `IMPLEMENTATION_SUMMARY.md` | Complete overview |
| `USER_TRACKING_GUIDE.md` | Detailed API documentation |
| `QUICK_SETUP.md` | Setup instructions |
| `README_TRACKING.md` | This file - Quick reference |

---

## 🆘 Troubleshooting

### Email Not Sending?
- ✅ Check SMTP credentials
- ✅ Use Gmail App Password
- ✅ Check backend console logs

### Data Not Persisting?
- ✅ Expected - in-memory storage
- ✅ Restart clears data
- ✅ Migrate to database

### CORS Errors?
- ✅ Frontend: localhost:5173
- ✅ Backend: localhost:8000
- ✅ Check CORS settings

### TypeScript Errors?
- ✅ Run `npm install`
- ✅ Check imports
- ✅ Verify types

---

## ✨ Features at a Glance

| Feature | Status | Description |
|---------|--------|-------------|
| Welcome Email | ✅ | Beautiful HTML email on signup |
| Diet Tracking | ✅ | Plans & meal logging |
| Exercise Tracking | ✅ | Plans & workout logging |
| Water Tracking | ✅ | Daily water intake |
| Sleep Tracking | ✅ | Sleep hours & quality |
| Health Metrics | ✅ | Weight, BP, HR, blood sugar |
| Dashboard | ✅ | Weekly summaries |
| UI Component | ✅ | Pre-built HealthTracker |
| API Service | ✅ | TypeScript service |
| Documentation | ✅ | Complete guides |
| Test Suite | ✅ | Automated tests |

---

## 🎉 You're Ready!

Everything is set up and ready to use. Start by:

1. **Testing** - Run `python test_tracking.py`
2. **Configuring** - Set up SMTP for emails
3. **Using** - Try the HealthTracker component
4. **Building** - Integrate into your app

**Happy tracking! 🌿**

---

**Need Help?**
- Check documentation files
- Review backend logs
- Test with provided scripts
- Check browser DevTools

**Made with ❤️ for Dhanvantari**
