/**
 * User Tracking Service
 * Handles diet plans, exercise tracking, water intake, sleep logs, and health metrics
 */

const API_BASE_URL = 'http://localhost:8000/api/v1';

export interface DietPlan {
    id?: string;
    user_id: string;
    plan_name: string;
    description?: string;
    start_date: string;
    end_date?: string;
    is_active: boolean;
}

export interface DietEntry {
    id?: string;
    user_id: string;
    diet_plan_id?: string;
    date: string;
    meal_type: 'breakfast' | 'lunch' | 'dinner' | 'snack';
    food_items: string[];
    calories?: number;
    notes?: string;
}

export interface ExercisePlan {
    id?: string;
    user_id: string;
    plan_name: string;
    description?: string;
    start_date: string;
    end_date?: string;
    is_active: boolean;
}

export interface ExerciseEntry {
    id?: string;
    user_id: string;
    exercise_plan_id?: string;
    date: string;
    exercise_type: 'cardio' | 'strength' | 'yoga' | 'meditation' | 'walking' | 'running' | 'cycling' | 'swimming' | 'other';
    exercise_name: string;
    duration_minutes: number;
    calories_burned?: number;
    notes?: string;
}

export interface WaterIntake {
    id?: string;
    user_id: string;
    date: string;
    glasses: number;
    ml?: number;
}

export interface SleepLog {
    id?: string;
    user_id: string;
    date: string;
    hours: number;
    quality?: 'poor' | 'fair' | 'good' | 'excellent';
    notes?: string;
}

export interface HealthMetrics {
    id?: string;
    user_id: string;
    date: string;
    weight?: number;
    blood_pressure_systolic?: number;
    blood_pressure_diastolic?: number;
    heart_rate?: number;
    blood_sugar?: number;
    notes?: string;
}

export interface DashboardSummary {
    diet: {
        entries_this_week: number;
        total_calories: number;
    };
    exercise: {
        sessions_this_week: number;
        total_minutes: number;
        calories_burned: number;
    };
    water: {
        today_glasses: number;
        goal: number;
    };
    sleep: {
        average_hours: number;
        logs_this_week: number;
    };
    health_metrics: {
        latest: HealthMetrics | null;
        count_this_week: number;
    };
}

// ==================== USER REGISTRATION ====================

export const registerUser = async (userId: string, email: string, fullName: string) => {
    try {
        const response = await fetch(`${API_BASE_URL}/users/register`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                user_id: userId,
                email: email,
                full_name: fullName
            })
        });

        const data = await response.json();
        return data;
    } catch (error) {
        console.error('Error registering user:', error);
        throw error;
    }
};

// ==================== DIET TRACKING ====================

export const createDietPlan = async (userId: string, plan: Omit<DietPlan, 'user_id'>) => {
    try {
        const response = await fetch(`${API_BASE_URL}/users/${userId}/diet/plans`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(plan)
        });
        return await response.json();
    } catch (error) {
        console.error('Error creating diet plan:', error);
        throw error;
    }
};

export const getDietPlans = async (userId: string) => {
    try {
        const response = await fetch(`${API_BASE_URL}/users/${userId}/diet/plans`);
        return await response.json();
    } catch (error) {
        console.error('Error fetching diet plans:', error);
        throw error;
    }
};

export const createDietEntry = async (userId: string, entry: Omit<DietEntry, 'user_id'>) => {
    try {
        const response = await fetch(`${API_BASE_URL}/users/${userId}/diet/entries`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(entry)
        });
        return await response.json();
    } catch (error) {
        console.error('Error creating diet entry:', error);
        throw error;
    }
};

export const getDietEntries = async (userId: string, startDate?: string, endDate?: string) => {
    try {
        let url = `${API_BASE_URL}/users/${userId}/diet/entries`;
        const params = new URLSearchParams();
        if (startDate) params.append('start_date', startDate);
        if (endDate) params.append('end_date', endDate);
        if (params.toString()) url += `?${params.toString()}`;

        const response = await fetch(url);
        return await response.json();
    } catch (error) {
        console.error('Error fetching diet entries:', error);
        throw error;
    }
};

// ==================== EXERCISE TRACKING ====================

export const createExercisePlan = async (userId: string, plan: Omit<ExercisePlan, 'user_id'>) => {
    try {
        const response = await fetch(`${API_BASE_URL}/users/${userId}/exercise/plans`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(plan)
        });
        return await response.json();
    } catch (error) {
        console.error('Error creating exercise plan:', error);
        throw error;
    }
};

export const getExercisePlans = async (userId: string) => {
    try {
        const response = await fetch(`${API_BASE_URL}/users/${userId}/exercise/plans`);
        return await response.json();
    } catch (error) {
        console.error('Error fetching exercise plans:', error);
        throw error;
    }
};

export const createExerciseEntry = async (userId: string, entry: Omit<ExerciseEntry, 'user_id'>) => {
    try {
        const response = await fetch(`${API_BASE_URL}/users/${userId}/exercise/entries`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(entry)
        });
        return await response.json();
    } catch (error) {
        console.error('Error creating exercise entry:', error);
        throw error;
    }
};

export const getExerciseEntries = async (userId: string, startDate?: string, endDate?: string) => {
    try {
        let url = `${API_BASE_URL}/users/${userId}/exercise/entries`;
        const params = new URLSearchParams();
        if (startDate) params.append('start_date', startDate);
        if (endDate) params.append('end_date', endDate);
        if (params.toString()) url += `?${params.toString()}`;

        const response = await fetch(url);
        return await response.json();
    } catch (error) {
        console.error('Error fetching exercise entries:', error);
        throw error;
    }
};

// ==================== WATER INTAKE ====================

export const logWaterIntake = async (userId: string, intake: Omit<WaterIntake, 'user_id'>) => {
    try {
        const response = await fetch(`${API_BASE_URL}/users/${userId}/water`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(intake)
        });
        return await response.json();
    } catch (error) {
        console.error('Error logging water intake:', error);
        throw error;
    }
};

export const getWaterIntake = async (userId: string, date?: string) => {
    try {
        let url = `${API_BASE_URL}/users/${userId}/water`;
        if (date) url += `?date=${date}`;

        const response = await fetch(url);
        return await response.json();
    } catch (error) {
        console.error('Error fetching water intake:', error);
        throw error;
    }
};

// ==================== SLEEP TRACKING ====================

export const logSleep = async (userId: string, log: Omit<SleepLog, 'user_id'>) => {
    try {
        const response = await fetch(`${API_BASE_URL}/users/${userId}/sleep`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(log)
        });
        return await response.json();
    } catch (error) {
        console.error('Error logging sleep:', error);
        throw error;
    }
};

export const getSleepLogs = async (userId: string, startDate?: string, endDate?: string) => {
    try {
        let url = `${API_BASE_URL}/users/${userId}/sleep`;
        const params = new URLSearchParams();
        if (startDate) params.append('start_date', startDate);
        if (endDate) params.append('end_date', endDate);
        if (params.toString()) url += `?${params.toString()}`;

        const response = await fetch(url);
        return await response.json();
    } catch (error) {
        console.error('Error fetching sleep logs:', error);
        throw error;
    }
};

// ==================== HEALTH METRICS ====================

export const logHealthMetrics = async (userId: string, metrics: Omit<HealthMetrics, 'user_id'>) => {
    try {
        const response = await fetch(`${API_BASE_URL}/users/${userId}/health-metrics`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(metrics)
        });
        return await response.json();
    } catch (error) {
        console.error('Error logging health metrics:', error);
        throw error;
    }
};

export const getHealthMetrics = async (userId: string, startDate?: string, endDate?: string) => {
    try {
        let url = `${API_BASE_URL}/users/${userId}/health-metrics`;
        const params = new URLSearchParams();
        if (startDate) params.append('start_date', startDate);
        if (endDate) params.append('end_date', endDate);
        if (params.toString()) url += `?${params.toString()}`;

        const response = await fetch(url);
        return await response.json();
    } catch (error) {
        console.error('Error fetching health metrics:', error);
        throw error;
    }
};

// ==================== DASHBOARD ====================

export const getDashboardSummary = async (userId: string): Promise<{ status: string; summary: DashboardSummary }> => {
    try {
        const response = await fetch(`${API_BASE_URL}/users/${userId}/dashboard`);
        return await response.json();
    } catch (error) {
        console.error('Error fetching dashboard summary:', error);
        throw error;
    }
};
