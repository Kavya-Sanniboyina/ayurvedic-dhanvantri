# Quick Setup Guide - User Tracking & Welcome Email

## ✅ What's Been Implemented

### 1. Backend Features
- ✅ User registration endpoint with welcome email
- ✅ Diet tracking (plans & entries)
- ✅ Exercise tracking (plans & entries)
- ✅ Water intake logging
- ✅ Sleep tracking
- ✅ Health metrics tracking
- ✅ Dashboard summary endpoint
- ✅ Beautiful welcome email template

### 2. Frontend Features
- ✅ Tracking service with TypeScript interfaces
- ✅ Sample HealthTracker component
- ✅ Integration with signup flow

## 🚀 Getting Started

### Step 1: Configure Email Service (Optional but Recommended)

To enable welcome emails, add these to `backend/backend/.env`:

```env
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
```

**For Gmail:**
1. Enable 2-Factor Authentication
2. Go to: https://myaccount.google.com/apppasswords
3. Generate an App Password
4. Use that password in SMTP_PASSWORD

### Step 2: Test the Backend

The backend should already be running. Test the endpoints:

```bash
# Test user registration (will send welcome email if configured)
curl -X POST http://localhost:8000/api/v1/users/register \
  -H "Content-Type: application/json" \
  -d "{\"user_id\":\"test-123\",\"email\":\"your-email@example.com\",\"full_name\":\"Test User\"}"

# Test diet entry
curl -X POST http://localhost:8000/api/v1/users/test-123/diet/entries \
  -H "Content-Type: application/json" \
  -d "{\"date\":\"2026-02-05\",\"meal_type\":\"breakfast\",\"food_items\":[\"Oats\",\"Banana\"],\"calories\":300}"

# Test dashboard
curl http://localhost:8000/api/v1/users/test-123/dashboard
```

### Step 3: Use the HealthTracker Component

Add the HealthTracker to your app routing:

```typescript
// In your App.tsx or router configuration
import HealthTracker from '@/components/HealthTracker';

// Add route
<Route path="/tracker" element={<HealthTracker />} />
```

Or use it in any existing page:

```typescript
import HealthTracker from '@/components/HealthTracker';

const MyPage = () => {
    return (
        <div>
            <HealthTracker />
        </div>
    );
};
```

### Step 4: Test User Registration with Email

1. Go to the signup page: http://localhost:5173/signup
2. Register a new user with a valid email
3. Check the browser console for registration status
4. Check your email inbox for the welcome message

## 📊 Using the Tracking Features

### From Your Components:

```typescript
import {
    createDietEntry,
    createExerciseEntry,
    logWaterIntake,
    logSleep,
    getDashboardSummary
} from '@/services/trackingService';

// Log a meal
await createDietEntry(userId, {
    date: '2026-02-05',
    meal_type: 'breakfast',
    food_items: ['Oats', 'Fruits'],
    calories: 350
});

// Log exercise
await createExerciseEntry(userId, {
    date: '2026-02-05',
    exercise_type: 'yoga',
    exercise_name: 'Surya Namaskar',
    duration_minutes: 30,
    calories_burned: 120
});

// Log water
await logWaterIntake(userId, {
    date: '2026-02-05',
    glasses: 8,
    ml: 2000
});

// Get dashboard summary
const dashboard = await getDashboardSummary(userId);
console.log(dashboard.summary);
```

## 📁 Files Created/Modified

### Backend:
- ✅ `backend/backend/database.py` - Database models and in-memory storage
- ✅ `backend/backend/main.py` - Added tracking endpoints
- ✅ `backend/backend/services/email_service.py` - Added welcome email method

### Frontend:
- ✅ `src/services/trackingService.ts` - Tracking API service
- ✅ `src/components/HealthTracker.tsx` - Sample tracking component
- ✅ `src/pages/auth/Signup.tsx` - Integrated registration with email

### Documentation:
- ✅ `USER_TRACKING_GUIDE.md` - Comprehensive guide
- ✅ `QUICK_SETUP.md` - This file

## 🎯 Available Endpoints

### User Management
- `POST /api/v1/users/register` - Register user & send welcome email
- `GET /api/v1/users/{user_id}/profile` - Get user profile
- `PUT /api/v1/users/{user_id}/profile` - Update user profile

### Diet Tracking
- `POST /api/v1/users/{user_id}/diet/plans` - Create diet plan
- `GET /api/v1/users/{user_id}/diet/plans` - Get diet plans
- `POST /api/v1/users/{user_id}/diet/entries` - Log meal
- `GET /api/v1/users/{user_id}/diet/entries` - Get diet entries

### Exercise Tracking
- `POST /api/v1/users/{user_id}/exercise/plans` - Create exercise plan
- `GET /api/v1/users/{user_id}/exercise/plans` - Get exercise plans
- `POST /api/v1/users/{user_id}/exercise/entries` - Log workout
- `GET /api/v1/users/{user_id}/exercise/entries` - Get exercise entries

### Water & Sleep
- `POST /api/v1/users/{user_id}/water` - Log water intake
- `GET /api/v1/users/{user_id}/water` - Get water intake
- `POST /api/v1/users/{user_id}/sleep` - Log sleep
- `GET /api/v1/users/{user_id}/sleep` - Get sleep logs

### Health Metrics
- `POST /api/v1/users/{user_id}/health-metrics` - Log health metrics
- `GET /api/v1/users/{user_id}/health-metrics` - Get health metrics

### Dashboard
- `GET /api/v1/users/{user_id}/dashboard` - Get comprehensive summary

## 🔍 Testing Checklist

- [ ] Backend server is running on port 8000
- [ ] Frontend is running on port 5173
- [ ] SMTP credentials configured (optional)
- [ ] User registration works
- [ ] Welcome email received (if SMTP configured)
- [ ] Can create diet entries
- [ ] Can create exercise entries
- [ ] Can log water intake
- [ ] Can log sleep
- [ ] Dashboard shows correct summary

## ⚠️ Important Notes

### Data Persistence
- Currently using **in-memory storage**
- Data will be **lost when backend restarts**
- For production, migrate to Supabase or PostgreSQL

### Email Service
- Email sending is **optional**
- App works fine without SMTP configuration
- Users will still be registered, just won't receive email

### User ID
- Currently using mock user IDs
- Integrate with your actual authentication system
- Use real user IDs from Supabase auth

## 🎨 Customization

### Customize Welcome Email
Edit `backend/backend/services/email_service.py` - `send_welcome_email()` method

### Customize Tracking Forms
Edit `src/components/HealthTracker.tsx` to match your design

### Add More Tracking Categories
1. Add model to `backend/backend/database.py`
2. Add endpoints to `backend/backend/main.py`
3. Add service methods to `src/services/trackingService.ts`
4. Update UI components

## 📚 Next Steps

1. **Test the features** - Try all tracking endpoints
2. **Customize the UI** - Match your app's design
3. **Add to navigation** - Link HealthTracker in your menu
4. **Set up email** - Configure SMTP for welcome emails
5. **Migrate to database** - Move from in-memory to Supabase
6. **Add visualizations** - Create charts for tracking data

## 🆘 Troubleshooting

### Email not sending?
- Check SMTP credentials
- Verify Gmail App Password
- Check backend console logs

### Data not persisting?
- Expected - using in-memory storage
- Restart backend to clear data
- Migrate to database for persistence

### CORS errors?
- Ensure frontend is on localhost:5173
- Ensure backend is on localhost:8000

### TypeScript errors?
- Run `npm install` to ensure dependencies
- Check that all imports are correct

## 📞 Support

For detailed documentation, see:
- `USER_TRACKING_GUIDE.md` - Complete API documentation
- Backend console logs - For debugging
- Browser DevTools - For network requests

---

**Ready to track your health! 🌿**
