# User Tracking & Welcome Email Features

## Overview
This document describes the new user tracking features and welcome email system implemented in the Dhanvantari application.

## Features Implemented

### 1. **Welcome Email System** 📧
When a user registers in the application, they automatically receive a beautifully designed welcome email.

#### Email Content:
- **Personalized greeting** with user's name
- **Feature overview** - All available features in the app
- **Quick health tips** to get started
- **Call-to-action** button to start their wellness journey
- **Inspirational quote** about health
- **Professional branding** with gradient headers and styled content

#### Configuration:
To enable email sending, configure the following environment variables in `backend/backend/.env`:

```env
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
```

**Note for Gmail users:**
- Use an App Password, not your regular password
- Enable 2-factor authentication on your Google account
- Generate an App Password: Google Account → Security → 2-Step Verification → App passwords

#### Testing:
1. Register a new user through the signup page
2. Check the backend console for email status
3. Check your email inbox for the welcome message

---

### 2. **User Tracking Features** 📊

#### A. Diet Tracking 🍃
Users can create diet plans and log their meals.

**Endpoints:**
- `POST /api/v1/users/{user_id}/diet/plans` - Create a diet plan
- `GET /api/v1/users/{user_id}/diet/plans` - Get all diet plans
- `POST /api/v1/users/{user_id}/diet/entries` - Log a meal
- `GET /api/v1/users/{user_id}/diet/entries` - Get diet entries (with date filtering)

**Example Usage:**
```typescript
import { createDietPlan, createDietEntry } from '@/services/trackingService';

// Create a diet plan
const plan = await createDietPlan(userId, {
    plan_name: "Ayurvedic Detox Plan",
    description: "7-day cleansing diet",
    start_date: "2026-02-05",
    end_date: "2026-02-12",
    is_active: true
});

// Log a meal
const entry = await createDietEntry(userId, {
    date: "2026-02-05",
    meal_type: "breakfast",
    food_items: ["Oatmeal", "Fruits", "Green Tea"],
    calories: 350,
    notes: "Felt energized"
});
```

#### B. Exercise Tracking 🏃
Track workouts and exercise routines.

**Endpoints:**
- `POST /api/v1/users/{user_id}/exercise/plans` - Create an exercise plan
- `GET /api/v1/users/{user_id}/exercise/plans` - Get all exercise plans
- `POST /api/v1/users/{user_id}/exercise/entries` - Log a workout
- `GET /api/v1/users/{user_id}/exercise/entries` - Get exercise entries

**Exercise Types:**
- Cardio
- Strength
- Yoga
- Meditation
- Walking
- Running
- Cycling
- Swimming
- Other

**Example Usage:**
```typescript
import { createExerciseEntry } from '@/services/trackingService';

const workout = await createExerciseEntry(userId, {
    date: "2026-02-05",
    exercise_type: "yoga",
    exercise_name: "Surya Namaskar",
    duration_minutes: 30,
    calories_burned: 120,
    notes: "Morning practice"
});
```

#### C. Water Intake Tracking 💧
Monitor daily water consumption.

**Endpoints:**
- `POST /api/v1/users/{user_id}/water` - Log water intake
- `GET /api/v1/users/{user_id}/water` - Get water intake (with date filtering)

**Example Usage:**
```typescript
import { logWaterIntake } from '@/services/trackingService';

const water = await logWaterIntake(userId, {
    date: "2026-02-05",
    glasses: 8,
    ml: 2000
});
```

#### D. Sleep Tracking 💤
Log and monitor sleep patterns.

**Endpoints:**
- `POST /api/v1/users/{user_id}/sleep` - Log sleep data
- `GET /api/v1/users/{user_id}/sleep` - Get sleep logs

**Sleep Quality Options:**
- Poor
- Fair
- Good
- Excellent

**Example Usage:**
```typescript
import { logSleep } from '@/services/trackingService';

const sleep = await logSleep(userId, {
    date: "2026-02-05",
    hours: 7.5,
    quality: "good",
    notes: "Woke up refreshed"
});
```

#### E. Health Metrics Tracking 📈
Track vital health statistics.

**Endpoints:**
- `POST /api/v1/users/{user_id}/health-metrics` - Log health metrics
- `GET /api/v1/users/{user_id}/health-metrics` - Get health metrics

**Trackable Metrics:**
- Weight (kg)
- Blood Pressure (systolic/diastolic)
- Heart Rate (bpm)
- Blood Sugar (mg/dL)

**Example Usage:**
```typescript
import { logHealthMetrics } from '@/services/trackingService';

const metrics = await logHealthMetrics(userId, {
    date: "2026-02-05",
    weight: 70.5,
    blood_pressure_systolic: 120,
    blood_pressure_diastolic: 80,
    heart_rate: 72,
    blood_sugar: 95,
    notes: "Morning measurement"
});
```

#### F. Dashboard Summary 📊
Get a comprehensive overview of all tracking data.

**Endpoint:**
- `GET /api/v1/users/{user_id}/dashboard` - Get dashboard summary

**Returns:**
- Diet summary (entries this week, total calories)
- Exercise summary (sessions, total minutes, calories burned)
- Water intake (today's glasses vs goal)
- Sleep summary (average hours, logs this week)
- Latest health metrics

**Example Usage:**
```typescript
import { getDashboardSummary } from '@/services/trackingService';

const dashboard = await getDashboardSummary(userId);
console.log(dashboard.summary);
/*
{
    diet: { entries_this_week: 15, total_calories: 10500 },
    exercise: { sessions_this_week: 5, total_minutes: 180, calories_burned: 850 },
    water: { today_glasses: 6, goal: 8 },
    sleep: { average_hours: 7.2, logs_this_week: 6 },
    health_metrics: { latest: {...}, count_this_week: 3 }
}
*/
```

---

## Database Schema

### In-Memory Storage (Development)
Currently using in-memory storage for development. Data is stored in `backend/backend/database.py`.

### Models:
- **UserProfile** - User information and preferences
- **DietPlan** - Diet plan templates
- **DietEntry** - Individual meal logs
- **ExercisePlan** - Exercise plan templates
- **ExerciseEntry** - Individual workout logs
- **WaterIntake** - Daily water consumption
- **SleepLog** - Sleep tracking data
- **HealthMetrics** - Vital statistics

---

## Integration Guide

### Frontend Integration

1. **Import the tracking service:**
```typescript
import {
    createDietPlan,
    createExerciseEntry,
    logWaterIntake,
    logSleep,
    logHealthMetrics,
    getDashboardSummary
} from '@/services/trackingService';
```

2. **Use in your components:**
```typescript
const MyComponent = () => {
    const [userId, setUserId] = useState('user-123');
    
    const handleLogMeal = async () => {
        try {
            const result = await createDietEntry(userId, {
                date: new Date().toISOString().split('T')[0],
                meal_type: 'breakfast',
                food_items: ['Oats', 'Banana'],
                calories: 300
            });
            console.log('Meal logged:', result);
        } catch (error) {
            console.error('Error logging meal:', error);
        }
    };
    
    return <button onClick={handleLogMeal}>Log Meal</button>;
};
```

### Backend Integration

The backend automatically handles:
- User registration with welcome email
- Data storage and retrieval
- Date filtering for historical data
- Dashboard summary calculations

---

## API Response Format

All endpoints return a consistent format:

**Success Response:**
```json
{
    "status": "success",
    "data": { ... }
}
```

**Error Response:**
```json
{
    "detail": "Error message here"
}
```

---

## Future Enhancements

### Planned Features:
1. **Database Migration** - Move from in-memory to Supabase/PostgreSQL
2. **Data Visualization** - Charts and graphs for tracking trends
3. **Goal Setting** - Allow users to set and track health goals
4. **Reminders** - Email/push notifications for tracking reminders
5. **Export Data** - Download tracking data as CSV/PDF
6. **Social Features** - Share progress with friends
7. **AI Recommendations** - Personalized suggestions based on tracking data
8. **Integration with Wearables** - Sync with fitness trackers

---

## Troubleshooting

### Email Not Sending
1. Check SMTP credentials in `.env` file
2. Ensure Gmail App Password is used (not regular password)
3. Check backend console for error messages
4. Verify SMTP port (587 for TLS)

### Data Not Persisting
- Currently using in-memory storage
- Data will be lost when server restarts
- Implement database migration for persistence

### CORS Errors
- Backend allows `localhost` origins
- Check that frontend is running on `http://localhost:5173`
- Backend should be on `http://localhost:8000`

---

## Testing

### Manual Testing Steps:

1. **Test Welcome Email:**
   - Register a new user
   - Check email inbox
   - Verify email content and formatting

2. **Test Diet Tracking:**
   - Create a diet plan
   - Log multiple meals
   - Retrieve entries with date filtering

3. **Test Exercise Tracking:**
   - Create an exercise plan
   - Log workouts
   - Verify calorie calculations

4. **Test Dashboard:**
   - Add data across all categories
   - Fetch dashboard summary
   - Verify calculations are correct

### API Testing with cURL:

```bash
# Register user
curl -X POST http://localhost:8000/api/v1/users/register \
  -H "Content-Type: application/json" \
  -d '{"user_id":"test-123","email":"test@example.com","full_name":"Test User"}'

# Create diet entry
curl -X POST http://localhost:8000/api/v1/users/test-123/diet/entries \
  -H "Content-Type: application/json" \
  -d '{"date":"2026-02-05","meal_type":"breakfast","food_items":["Oats"],"calories":300}'

# Get dashboard
curl http://localhost:8000/api/v1/users/test-123/dashboard
```

---

## Support

For issues or questions:
1. Check backend console logs
2. Verify API endpoints are accessible
3. Review this documentation
4. Check network requests in browser DevTools

---

**Last Updated:** February 4, 2026  
**Version:** 1.0  
**Author:** Dhanvantari Development Team
