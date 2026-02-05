"""
Database models and utilities for user tracking features
"""
from typing import Optional, List, Dict
from datetime import datetime, date
from pydantic import BaseModel, EmailStr
from enum import Enum

class MealType(str, Enum):
    BREAKFAST = "breakfast"
    LUNCH = "lunch"
    DINNER = "dinner"
    SNACK = "snack"

class ExerciseType(str, Enum):
    CARDIO = "cardio"
    STRENGTH = "strength"
    YOGA = "yoga"
    MEDITATION = "meditation"
    WALKING = "walking"
    RUNNING = "running"
    CYCLING = "cycling"
    SWIMMING = "swimming"
    OTHER = "other"

# Pydantic Models for Request/Response
class UserProfile(BaseModel):
    user_id: str
    email: EmailStr
    full_name: Optional[str] = None
    age: Optional[int] = None
    gender: Optional[str] = None
    height: Optional[float] = None  # in cm
    weight: Optional[float] = None  # in kg
    health_goals: Optional[List[str]] = []
    dietary_preferences: Optional[List[str]] = []
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

class DietPlan(BaseModel):
    id: Optional[str] = None
    user_id: str
    plan_name: str
    description: Optional[str] = None
    start_date: date
    end_date: Optional[date] = None
    is_active: bool = True
    created_at: Optional[datetime] = None

class DietEntry(BaseModel):
    id: Optional[str] = None
    user_id: str
    diet_plan_id: Optional[str] = None
    date: date
    meal_type: MealType
    food_items: List[str]
    calories: Optional[int] = None
    notes: Optional[str] = None
    created_at: Optional[datetime] = None

class ExercisePlan(BaseModel):
    id: Optional[str] = None
    user_id: str
    plan_name: str
    description: Optional[str] = None
    start_date: date
    end_date: Optional[date] = None
    is_active: bool = True
    created_at: Optional[datetime] = None

class ExerciseEntry(BaseModel):
    id: Optional[str] = None
    user_id: str
    exercise_plan_id: Optional[str] = None
    date: date
    exercise_type: ExerciseType
    exercise_name: str
    duration_minutes: int
    calories_burned: Optional[int] = None
    notes: Optional[str] = None
    created_at: Optional[datetime] = None

class WaterIntake(BaseModel):
    id: Optional[str] = None
    user_id: str
    date: date
    glasses: int
    ml: Optional[int] = None
    created_at: Optional[datetime] = None

class SleepLog(BaseModel):
    id: Optional[str] = None
    user_id: str
    date: date
    hours: float
    quality: Optional[str] = None  # poor, fair, good, excellent
    notes: Optional[str] = None
    created_at: Optional[datetime] = None

class HealthMetrics(BaseModel):
    id: Optional[str] = None
    user_id: str
    date: date
    weight: Optional[float] = None
    blood_pressure_systolic: Optional[int] = None
    blood_pressure_diastolic: Optional[int] = None
    heart_rate: Optional[int] = None
    blood_sugar: Optional[float] = None
    notes: Optional[str] = None
    created_at: Optional[datetime] = None

# In-memory storage with JSON persistence for Users
import json
import os

class InMemoryDatabase:
    def __init__(self):
        self.users: Dict[str, UserProfile] = {}
        self.diet_plans: Dict[str, List[DietPlan]] = {}
        self.diet_entries: Dict[str, List[DietEntry]] = {}
        self.exercise_plans: Dict[str, List[ExercisePlan]] = {}
        self.exercise_entries: Dict[str, List[ExerciseEntry]] = {}
        self.water_intake: Dict[str, List[WaterIntake]] = {}
        self.sleep_logs: Dict[str, List[SleepLog]] = {}
        self.health_metrics: Dict[str, List[HealthMetrics]] = {}
        
        # Load users from file
        self.load_users()

    def load_users(self):
        try:
            if os.path.exists("users.json"):
                with open("users.json", "r") as f:
                    data = json.load(f)
                    for uid, udata in data.items():
                        self.users[uid] = UserProfile(**udata)
                print(f"DEBUG: Loaded {len(self.users)} users from users.json")
        except Exception as e:
            print(f"Error loading DB: {e}")

    def save_users(self):
        try:
            with open("users.json", "w") as f:
                # pydantic .json() returns a string, so we load it back to dict for the main wrapping dict
                data = {uid: json.loads(u.json()) for uid, u in self.users.items()}
                json.dump(data, f, indent=2)
        except Exception as e:
            print(f"Error saving DB: {e}")

    def add_user(self, user: UserProfile):
        print(f"DEBUG: Adding user {user.user_id} to DB. Current count: {len(self.users)}")
        self.users[user.user_id] = user
        self.save_users() # Persist!
        return user

    def get_user(self, user_id: str) -> Optional[UserProfile]:
        print(f"DEBUG: Fetching user {user_id}. Available: {list(self.users.keys())}")
        return self.users.get(user_id)
    
    def get_all_users(self) -> List[UserProfile]:
        """Get all registered users"""
        print(f"DEBUG: Getting all users. Count: {len(self.users)}")
        return list(self.users.values())
    
    def get_user_profile(self, user_id: str) -> Optional[UserProfile]:
        """Alias for get_user for consistency with API"""
        return self.get_user(user_id)

    def add_diet_plan(self, plan: DietPlan):
        if plan.user_id not in self.diet_plans:
            self.diet_plans[plan.user_id] = []
        plan.id = f"dp_{len(self.diet_plans[plan.user_id])}"
        self.diet_plans[plan.user_id].append(plan)
        return plan

    def get_diet_plans(self, user_id: str) -> List[DietPlan]:
        return self.diet_plans.get(user_id, [])

    def add_diet_entry(self, entry: DietEntry):
        if entry.user_id not in self.diet_entries:
            self.diet_entries[entry.user_id] = []
        entry.id = f"de_{len(self.diet_entries[entry.user_id])}"
        self.diet_entries[entry.user_id].append(entry)
        return entry

    def get_diet_entries(self, user_id: str, start_date: Optional[date] = None, end_date: Optional[date] = None) -> List[DietEntry]:
        entries = self.diet_entries.get(user_id, [])
        if start_date:
            entries = [e for e in entries if e.date >= start_date]
        if end_date:
            entries = [e for e in entries if e.date <= end_date]
        return entries

    def add_exercise_plan(self, plan: ExercisePlan):
        if plan.user_id not in self.exercise_plans:
            self.exercise_plans[plan.user_id] = []
        plan.id = f"ep_{len(self.exercise_plans[plan.user_id])}"
        self.exercise_plans[plan.user_id].append(plan)
        return plan

    def get_exercise_plans(self, user_id: str) -> List[ExercisePlan]:
        return self.exercise_plans.get(user_id, [])

    def add_exercise_entry(self, entry: ExerciseEntry):
        if entry.user_id not in self.exercise_entries:
            self.exercise_entries[entry.user_id] = []
        entry.id = f"ee_{len(self.exercise_entries[entry.user_id])}"
        self.exercise_entries[entry.user_id].append(entry)
        return entry

    def get_exercise_entries(self, user_id: str, start_date: Optional[date] = None, end_date: Optional[date] = None) -> List[ExerciseEntry]:
        entries = self.exercise_entries.get(user_id, [])
        if start_date:
            entries = [e for e in entries if e.date >= start_date]
        if end_date:
            entries = [e for e in entries if e.date <= end_date]
        return entries

    def add_water_intake(self, intake: WaterIntake):
        if intake.user_id not in self.water_intake:
            self.water_intake[intake.user_id] = []
        intake.id = f"wi_{len(self.water_intake[intake.user_id])}"
        self.water_intake[intake.user_id].append(intake)
        return intake

    def get_water_intake(self, user_id: str, date: Optional[date] = None) -> List[WaterIntake]:
        intakes = self.water_intake.get(user_id, [])
        if date:
            intakes = [i for i in intakes if i.date == date]
        return intakes

    def add_sleep_log(self, log: SleepLog):
        if log.user_id not in self.sleep_logs:
            self.sleep_logs[log.user_id] = []
        log.id = f"sl_{len(self.sleep_logs[log.user_id])}"
        self.sleep_logs[log.user_id].append(log)
        return log

    def get_sleep_logs(self, user_id: str, start_date: Optional[date] = None, end_date: Optional[date] = None) -> List[SleepLog]:
        logs = self.sleep_logs.get(user_id, [])
        if start_date:
            logs = [l for l in logs if l.date >= start_date]
        if end_date:
            logs = [l for l in logs if l.date <= end_date]
        return logs

    def add_health_metrics(self, metrics: HealthMetrics):
        if metrics.user_id not in self.health_metrics:
            self.health_metrics[metrics.user_id] = []
        metrics.id = f"hm_{len(self.health_metrics[metrics.user_id])}"
        self.health_metrics[metrics.user_id].append(metrics)
        return metrics

    def get_health_metrics(self, user_id: str, start_date: Optional[date] = None, end_date: Optional[date] = None) -> List[HealthMetrics]:
        metrics = self.health_metrics.get(user_id, [])
        if start_date:
            metrics = [m for m in metrics if m.date >= start_date]
        if end_date:
            metrics = [m for m in metrics if m.date <= end_date]
        return metrics
    
    def get_dashboard_summary(self, user_id: str) -> dict:
        """Get dashboard summary for email notifications"""
        from datetime import timedelta
        
        today = date.today()
        week_ago = today - timedelta(days=7)
        
        # Get data for the past week
        diet_entries = self.get_diet_entries(user_id, week_ago, today)
        exercise_entries = self.get_exercise_entries(user_id, week_ago, today)
        water_intakes = self.get_water_intake(user_id)
        sleep_logs = self.get_sleep_logs(user_id, week_ago, today)
        
        # Calculate summaries
        total_calories = sum(e.calories or 0 for e in diet_entries)
        total_exercise_minutes = sum(e.duration_minutes for e in exercise_entries)
        
        # Filter water and sleep for the week
        water_this_week = [w for w in water_intakes if week_ago <= w.date <= today]
        avg_water = sum(w.glasses for w in water_this_week) / len(water_this_week) if water_this_week else 0
        avg_sleep = sum(s.hours for s in sleep_logs) / len(sleep_logs) if sleep_logs else 0
        
        return {
            "diet": {
                "entries_this_week": len(diet_entries),
                "total_calories": total_calories
            },
            "exercise": {
                "sessions_this_week": len(exercise_entries),
                "total_minutes": total_exercise_minutes
            },
            "water": {
                "average_glasses": avg_water,
                "goal": 8
            },
            "sleep": {
                "average_hours": avg_sleep,
                "logs_this_week": len(sleep_logs)
            }
        }

# Global database instance
db = InMemoryDatabase()
