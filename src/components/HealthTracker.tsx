import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import {
    Activity, Apple, Droplet, Moon, Heart, TrendingUp,
    Plus, Calendar, Clock, Flame, Mail
} from 'lucide-react';
import {
    createDietEntry,
    createExerciseEntry,
    logWaterIntake,
    logSleep,
    logHealthMetrics,
    getDashboardSummary,
    DashboardSummary
} from '@/services/trackingService';
import { useAuth } from '@/context/AuthContext';

const HealthTracker = () => {
    const { user } = useAuth();
    const [dashboard, setDashboard] = useState<DashboardSummary | null>(null);
    const [loading, setLoading] = useState(true);
    const [activeTab, setActiveTab] = useState<'diet' | 'exercise' | 'water' | 'sleep' | 'metrics' | 'notifications'>('diet');

    // Form states
    const [mealForm, setMealForm] = useState({
        meal_type: 'breakfast' as const,
        food_items: '',
        calories: ''
    });

    const [exerciseForm, setExerciseForm] = useState({
        exercise_type: 'yoga' as const,
        exercise_name: '',
        duration_minutes: '',
        calories_burned: ''
    });

    const [waterGlasses, setWaterGlasses] = useState(0);
    const [sleepHours, setSleepHours] = useState('');
    const [sleepQuality, setSleepQuality] = useState<'poor' | 'fair' | 'good' | 'excellent'>('good');
    const [metricsForm, setMetricsForm] = useState({
        weight: '',
        heart_rate: '',
        blood_pressure_systolic: '',
        blood_pressure_diastolic: '',
        blood_sugar: ''
    });

    useEffect(() => {
        loadDashboard();
    }, [user]);

    const loadDashboard = async () => {
        if (!user?.id) return;

        try {
            setLoading(true);
            const result = await getDashboardSummary(user.id);
            setDashboard(result.summary);
        } catch (error) {
            console.error('Error loading dashboard:', error);
        } finally {
            setLoading(false);
        }
    };

    const handleLogMeal = async (e: React.FormEvent) => {
        e.preventDefault();
        if (!user?.id) return;

        try {
            await createDietEntry(user.id, {
                date: new Date().toISOString().split('T')[0],
                meal_type: mealForm.meal_type,
                food_items: mealForm.food_items.split(',').map(item => item.trim()),
                calories: parseInt(mealForm.calories) || undefined
            });

            setMealForm({ meal_type: 'breakfast', food_items: '', calories: '' });
            loadDashboard();
            alert('Meal logged successfully! 🍽️');
        } catch (error) {
            console.error('Error logging meal:', error);
            alert('Failed to log meal');
        }
    };

    const handleLogExercise = async (e: React.FormEvent) => {
        e.preventDefault();
        if (!user?.id) return;

        try {
            await createExerciseEntry(user.id, {
                date: new Date().toISOString().split('T')[0],
                exercise_type: exerciseForm.exercise_type,
                exercise_name: exerciseForm.exercise_name,
                duration_minutes: parseInt(exerciseForm.duration_minutes),
                calories_burned: parseInt(exerciseForm.calories_burned) || undefined
            });

            setExerciseForm({ exercise_type: 'yoga', exercise_name: '', duration_minutes: '', calories_burned: '' });
            loadDashboard();
            alert('Exercise logged successfully! 💪');
        } catch (error) {
            console.error('Error logging exercise:', error);
            alert('Failed to log exercise');
        }
    };

    const handleLogWater = async () => {
        if (!user?.id || waterGlasses === 0) return;

        try {
            await logWaterIntake(user.id, {
                date: new Date().toISOString().split('T')[0],
                glasses: waterGlasses,
                ml: waterGlasses * 250
            });

            setWaterGlasses(0);
            loadDashboard();
            alert('Water intake logged! 💧');
        } catch (error) {
            console.error('Error logging water:', error);
            alert('Failed to log water intake');
        }
    };

    const handleLogSleep = async (e: React.FormEvent) => {
        e.preventDefault();
        if (!user?.id) return;

        try {
            await logSleep(user.id, {
                date: new Date().toISOString().split('T')[0],
                hours: parseFloat(sleepHours),
                quality: sleepQuality
            });

            setSleepHours('');
            loadDashboard();
            alert('Sleep logged successfully! 😴');
        } catch (error) {
            console.error('Error logging sleep:', error);
            alert('Failed to log sleep');
        }
    };

    const handleLogMetrics = async (e: React.FormEvent) => {
        e.preventDefault();
        if (!user?.id) return;

        try {
            await logHealthMetrics(user.id, {
                date: new Date().toISOString().split('T')[0],
                weight: parseFloat(metricsForm.weight) || undefined,
                heart_rate: parseInt(metricsForm.heart_rate) || undefined,
                blood_pressure_systolic: parseInt(metricsForm.blood_pressure_systolic) || undefined,
                blood_pressure_diastolic: parseInt(metricsForm.blood_pressure_diastolic) || undefined,
                blood_sugar: parseInt(metricsForm.blood_sugar) || undefined
            });

            setMetricsForm({
                weight: '',
                heart_rate: '',
                blood_pressure_systolic: '',
                blood_pressure_diastolic: '',
                blood_sugar: ''
            });
            loadDashboard();
            alert('Health metrics logged successfully! ❤️');
        } catch (error) {
            console.error('Error logging health metrics:', error);
            alert('Failed to log health metrics');
        }
    };

    if (loading) {
        return (
            <div className="min-h-screen flex items-center justify-center">
                <div className="text-center">
                    <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary mx-auto mb-4"></div>
                    <p className="text-muted-foreground">Loading your health data...</p>
                </div>
            </div>
        );
    }

    return (
        <div className="min-h-screen bg-gradient-to-br from-background via-background to-secondary/10 p-6">
            <div className="max-w-7xl mx-auto">
                {/* Header */}
                <motion.div
                    initial={{ opacity: 0, y: -20 }}
                    animate={{ opacity: 1, y: 0 }}
                    className="mb-8"
                >
                    <h1 className="text-4xl font-bold text-foreground mb-2">Health Tracker 🌿</h1>
                    <p className="text-muted-foreground">Track your wellness journey</p>
                </motion.div>

                {/* Dashboard Summary Cards */}
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4 mb-8">
                    <StatCard
                        icon={<Apple className="w-6 h-6" />}
                        title="Diet"
                        value={dashboard?.diet.entries_this_week || 0}
                        subtitle="meals this week"
                        color="bg-green-500/10 text-green-500"
                    />
                    <StatCard
                        icon={<Activity className="w-6 h-6" />}
                        title="Exercise"
                        value={dashboard?.exercise.sessions_this_week || 0}
                        subtitle="sessions this week"
                        color="bg-blue-500/10 text-blue-500"
                    />
                    <StatCard
                        icon={<Droplet className="w-6 h-6" />}
                        title="Water"
                        value={`${dashboard?.water.today_glasses || 0}/${dashboard?.water.goal || 8}`}
                        subtitle="glasses today"
                        color="bg-cyan-500/10 text-cyan-500"
                    />
                    <StatCard
                        icon={<Moon className="w-6 h-6" />}
                        title="Sleep"
                        value={dashboard?.sleep.average_hours || 0}
                        subtitle="avg hours"
                        color="bg-purple-500/10 text-purple-500"
                    />
                    <StatCard
                        icon={<Heart className="w-6 h-6" />}
                        title="Vitals"
                        value={dashboard?.health_metrics.latest ? `${dashboard.health_metrics.latest.weight || '--'}kg` : '--'}
                        subtitle="latest weight"
                        color="bg-red-500/10 text-red-500"
                    />
                </div>

                {/* Tabs */}
                <div className="flex gap-2 mb-6 overflow-x-auto pb-2">
                    {[
                        { id: 'diet', label: 'Diet', icon: Apple },
                        { id: 'exercise', label: 'Exercise', icon: Activity },
                        { id: 'water', label: 'Water', icon: Droplet },
                        { id: 'sleep', label: 'Sleep', icon: Moon },
                        { id: 'metrics', label: 'Metrics', icon: Heart },
                        { id: 'notifications', label: 'Reminders', icon: Mail }
                    ].map((tab) => (
                        <button
                            key={tab.id}
                            onClick={() => setActiveTab(tab.id as any)}
                            className={`flex items-center gap-2 px-4 py-2 rounded-lg transition-all ${activeTab === tab.id
                                ? 'bg-primary text-primary-foreground'
                                : 'bg-card hover:bg-card/80 text-muted-foreground'
                                }`}
                        >
                            <tab.icon className="w-4 h-4" />
                            {tab.label}
                        </button>
                    ))}
                </div>

                {/* Content Area */}
                <motion.div
                    key={activeTab}
                    initial={{ opacity: 0, x: 20 }}
                    animate={{ opacity: 1, x: 0 }}
                    className="glass-card p-6 rounded-2xl"
                >
                    {activeTab === 'diet' && (
                        <form onSubmit={handleLogMeal} className="space-y-4">
                            <h2 className="text-2xl font-bold mb-4">Log Your Meal 🍽️</h2>

                            <div>
                                <label className="block text-sm font-medium mb-2">Meal Type</label>
                                <select
                                    value={mealForm.meal_type}
                                    onChange={(e) => setMealForm({ ...mealForm, meal_type: e.target.value as any })}
                                    className="w-full bg-secondary/20 border border-white/10 rounded-xl p-3"
                                >
                                    <option value="breakfast">Breakfast</option>
                                    <option value="lunch">Lunch</option>
                                    <option value="dinner">Dinner</option>
                                    <option value="snack">Snack</option>
                                </select>
                            </div>

                            <div>
                                <label className="block text-sm font-medium mb-2">Food Items (comma separated)</label>
                                <input
                                    type="text"
                                    value={mealForm.food_items}
                                    onChange={(e) => setMealForm({ ...mealForm, food_items: e.target.value })}
                                    placeholder="Oats, Banana, Almonds"
                                    className="w-full bg-secondary/20 border border-white/10 rounded-xl p-3"
                                    required
                                />
                            </div>

                            <div>
                                <label className="block text-sm font-medium mb-2">Calories (optional)</label>
                                <input
                                    type="number"
                                    value={mealForm.calories}
                                    onChange={(e) => setMealForm({ ...mealForm, calories: e.target.value })}
                                    placeholder="350"
                                    className="w-full bg-secondary/20 border border-white/10 rounded-xl p-3"
                                />
                            </div>

                            <button type="submit" className="w-full btn-sacred flex items-center justify-center gap-2">
                                <Plus className="w-5 h-5" />
                                Log Meal
                            </button>
                        </form>
                    )}

                    {activeTab === 'exercise' && (
                        <form onSubmit={handleLogExercise} className="space-y-4">
                            <h2 className="text-2xl font-bold mb-4">Log Your Workout 💪</h2>

                            <div>
                                <label className="block text-sm font-medium mb-2">Exercise Type</label>
                                <select
                                    value={exerciseForm.exercise_type}
                                    onChange={(e) => setExerciseForm({ ...exerciseForm, exercise_type: e.target.value as any })}
                                    className="w-full bg-secondary/20 border border-white/10 rounded-xl p-3"
                                >
                                    <option value="yoga">Yoga</option>
                                    <option value="cardio">Cardio</option>
                                    <option value="strength">Strength Training</option>
                                    <option value="meditation">Meditation</option>
                                    <option value="walking">Walking</option>
                                    <option value="running">Running</option>
                                    <option value="cycling">Cycling</option>
                                    <option value="swimming">Swimming</option>
                                </select>
                            </div>

                            <div>
                                <label className="block text-sm font-medium mb-2">Exercise Name</label>
                                <input
                                    type="text"
                                    value={exerciseForm.exercise_name}
                                    onChange={(e) => setExerciseForm({ ...exerciseForm, exercise_name: e.target.value })}
                                    placeholder="Surya Namaskar"
                                    className="w-full bg-secondary/20 border border-white/10 rounded-xl p-3"
                                    required
                                />
                            </div>

                            <div>
                                <label className="block text-sm font-medium mb-2">Duration (minutes)</label>
                                <input
                                    type="number"
                                    value={exerciseForm.duration_minutes}
                                    onChange={(e) => setExerciseForm({ ...exerciseForm, duration_minutes: e.target.value })}
                                    placeholder="30"
                                    className="w-full bg-secondary/20 border border-white/10 rounded-xl p-3"
                                    required
                                />
                            </div>

                            <div>
                                <label className="block text-sm font-medium mb-2">Calories Burned (optional)</label>
                                <input
                                    type="number"
                                    value={exerciseForm.calories_burned}
                                    onChange={(e) => setExerciseForm({ ...exerciseForm, calories_burned: e.target.value })}
                                    placeholder="120"
                                    className="w-full bg-secondary/20 border border-white/10 rounded-xl p-3"
                                />
                            </div>

                            <button type="submit" className="w-full btn-sacred flex items-center justify-center gap-2">
                                <Plus className="w-5 h-5" />
                                Log Exercise
                            </button>
                        </form>
                    )}

                    {activeTab === 'water' && (
                        <div className="space-y-6">
                            <h2 className="text-2xl font-bold mb-4">Water Intake 💧</h2>

                            <div className="text-center">
                                <div className="text-6xl font-bold text-primary mb-4">{waterGlasses}</div>
                                <p className="text-muted-foreground mb-6">glasses today</p>

                                <div className="flex gap-4 justify-center mb-6">
                                    <button
                                        onClick={() => setWaterGlasses(Math.max(0, waterGlasses - 1))}
                                        className="btn-sacred px-8"
                                    >
                                        -
                                    </button>
                                    <button
                                        onClick={() => setWaterGlasses(waterGlasses + 1)}
                                        className="btn-sacred px-8"
                                    >
                                        +
                                    </button>
                                </div>

                                <button
                                    onClick={handleLogWater}
                                    disabled={waterGlasses === 0}
                                    className="btn-sacred w-full max-w-md mx-auto"
                                >
                                    Log Water Intake
                                </button>
                            </div>
                        </div>
                    )}

                    {activeTab === 'sleep' && (
                        <form onSubmit={handleLogSleep} className="space-y-4">
                            <h2 className="text-2xl font-bold mb-4">Log Your Sleep 😴</h2>

                            <div>
                                <label className="block text-sm font-medium mb-2">Hours of Sleep</label>
                                <input
                                    type="number"
                                    step="0.5"
                                    value={sleepHours}
                                    onChange={(e) => setSleepHours(e.target.value)}
                                    placeholder="7.5"
                                    className="w-full bg-secondary/20 border border-white/10 rounded-xl p-3"
                                    required
                                />
                            </div>

                            <div>
                                <label className="block text-sm font-medium mb-2">Sleep Quality</label>
                                <select
                                    value={sleepQuality}
                                    onChange={(e) => setSleepQuality(e.target.value as any)}
                                    className="w-full bg-secondary/20 border border-white/10 rounded-xl p-3"
                                >
                                    <option value="poor">Poor</option>
                                    <option value="fair">Fair</option>
                                    <option value="good">Good</option>
                                    <option value="excellent">Excellent</option>
                                </select>
                            </div>

                            <button type="submit" className="w-full btn-sacred flex items-center justify-center gap-2">
                                <Plus className="w-5 h-5" />
                                Log Sleep
                            </button>
                        </form>
                    )}

                    {activeTab === 'metrics' && (
                        <form onSubmit={handleLogMetrics} className="space-y-4">
                            <h2 className="text-2xl font-bold mb-4">Log Health Metrics ❤️</h2>

                            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                                <div>
                                    <label className="block text-sm font-medium mb-2">Weight (kg)</label>
                                    <input
                                        type="number"
                                        step="0.1"
                                        value={metricsForm.weight}
                                        onChange={(e) => setMetricsForm({ ...metricsForm, weight: e.target.value })}
                                        placeholder="70.5"
                                        className="w-full bg-secondary/20 border border-white/10 rounded-xl p-3"
                                    />
                                </div>
                                <div>
                                    <label className="block text-sm font-medium mb-2">Heart Rate (bpm)</label>
                                    <input
                                        type="number"
                                        value={metricsForm.heart_rate}
                                        onChange={(e) => setMetricsForm({ ...metricsForm, heart_rate: e.target.value })}
                                        placeholder="72"
                                        className="w-full bg-secondary/20 border border-white/10 rounded-xl p-3"
                                    />
                                </div>
                                <div>
                                    <label className="block text-sm font-medium mb-2">Blood Pressure (Systolic)</label>
                                    <input
                                        type="number"
                                        value={metricsForm.blood_pressure_systolic}
                                        onChange={(e) => setMetricsForm({ ...metricsForm, blood_pressure_systolic: e.target.value })}
                                        placeholder="120"
                                        className="w-full bg-secondary/20 border border-white/10 rounded-xl p-3"
                                    />
                                </div>
                                <div>
                                    <label className="block text-sm font-medium mb-2">Blood Pressure (Diastolic)</label>
                                    <input
                                        type="number"
                                        value={metricsForm.blood_pressure_diastolic}
                                        onChange={(e) => setMetricsForm({ ...metricsForm, blood_pressure_diastolic: e.target.value })}
                                        placeholder="80"
                                        className="w-full bg-secondary/20 border border-white/10 rounded-xl p-3"
                                    />
                                </div>
                                <div className="md:col-span-2">
                                    <label className="block text-sm font-medium mb-2">Blood Sugar (mg/dL)</label>
                                    <input
                                        type="number"
                                        value={metricsForm.blood_sugar}
                                        onChange={(e) => setMetricsForm({ ...metricsForm, blood_sugar: e.target.value })}
                                        placeholder="95"
                                        className="w-full bg-secondary/20 border border-white/10 rounded-xl p-3"
                                    />
                                </div>
                            </div>

                            <button type="submit" className="w-full btn-sacred flex items-center justify-center gap-2">
                                <Plus className="w-5 h-5" />
                                Log Metrics
                            </button>
                        </form>
                    )}

                    {activeTab === 'notifications' && (
                        <div className="space-y-8">
                            <div className="flex items-center gap-3 mb-4">
                                <div className="p-3 rounded-xl bg-primary/20 text-primary">
                                    <Mail className="w-6 h-6" />
                                </div>
                                <h2 className="text-2xl font-bold">Health Reminders Center 📧</h2>
                            </div>

                            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                                <div className="p-6 rounded-2xl glass-card border-white/5 bg-white/5">
                                    <h3 className="text-xl font-semibold mb-3 flex items-center gap-2">
                                        <TrendingUp className="w-5 h-5 text-green-500" />
                                        Personal Reminder
                                    </h3>
                                    <p className="text-sm text-muted-foreground mb-6">
                                        Send an instant notification to your enrolled email to help you stay on track with your Ayurvedic daily routine.
                                    </p>
                                    <button
                                        onClick={async () => {
                                            if (!user?.id) return;
                                            try {
                                                const baseUrl = (import.meta as any).env?.VITE_BACKEND_URL || 'http://127.0.0.1:8000';
                                                const res = await fetch(`${baseUrl}/api/v1/users/${user.id}/send-health-reminder`, {
                                                    method: 'POST',
                                                    headers: { 'Content-Type': 'application/json' },
                                                    body: JSON.stringify({
                                                        user_id: user.id,
                                                        reminder_type: 'general',
                                                        message: 'Time for your daily health check-in! Don\'t forget to log your water and sleep in Dhanvantari AI. 🌿'
                                                    })
                                                });
                                                if (res.ok) alert('✅ Reminder email sent successfully! Check your inbox.');
                                                else alert('❌ Could not send email. Verify your SMTP settings in backend.');
                                            } catch (e) { alert('Backend connection failed.'); }
                                        }}
                                        className="btn-sacred w-full"
                                    >
                                        Send Me A Reminder
                                    </button>
                                </div>

                                <div className="p-6 rounded-2xl glass-card border-white/5 bg-white/5">
                                    <h3 className="text-xl font-semibold mb-3 flex items-center gap-2">
                                        <Activity className="w-5 h-5 text-blue-500" />
                                        Wellness Dashboard
                                    </h3>
                                    <p className="text-sm text-muted-foreground mb-6">
                                        Trigger a comprehensive health report for all users. This summarizes weekly progress and streaks (Admin Action).
                                    </p>
                                    <button
                                        onClick={async () => {
                                            const secret = prompt("Enter Dhanvantari Admin Secret:");
                                            if (secret !== "dhanvantari_admin_secret") {
                                                alert("Invalid security key.");
                                                return;
                                            }
                                            try {
                                                const baseUrl = (import.meta as any).env?.VITE_BACKEND_URL || 'http://127.0.0.1:8000';
                                                const res = await fetch(`${baseUrl}/api/v1/notifications/trigger-daily-updates?admin_key=${secret}`, {
                                                    method: 'POST'
                                                });
                                                const data = await res.json();
                                                alert(`✅ Processed ${data.total} users.\nSent: ${data.sent}\nFailed: ${data.failed}`);
                                            } catch (e) { alert('Backend processing error.'); }
                                        }}
                                        className="btn-sacred w-full opacity-80 hover:opacity-100"
                                    >
                                        Trigger Global Reports
                                    </button>
                                </div>
                            </div>

                            <div className="p-6 rounded-2xl bg-primary/5 border border-primary/10">
                                <h4 className="font-semibold mb-4 flex items-center gap-2">
                                    <Heart className="w-4 h-4 text-primary" />
                                    Smart Alerts System
                                </h4>
                                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-sm text-muted-foreground">
                                    <div className="flex items-center gap-2">✨ Welcome Onboarding</div>
                                    <div className="flex items-center gap-2">✨ Login Security Alerts</div>
                                    <div className="flex items-center gap-2">✨ Meal Log Encouragement</div>
                                    <div className="flex items-center gap-2">✨ Weekly Summaries</div>
                                </div>
                            </div>
                        </div>
                    )}
                </motion.div>
            </div>
        </div>
    );
};

// Stat Card Component
const StatCard = ({ icon, title, value, subtitle, color }: any) => (
    <motion.div
        whileHover={{ scale: 1.02 }}
        className="glass-card p-6 rounded-2xl"
    >
        <div className={`w-12 h-12 rounded-xl ${color} flex items-center justify-center mb-4`}>
            {icon}
        </div>
        <h3 className="text-sm font-medium text-muted-foreground mb-1">{title}</h3>
        <p className="text-3xl font-bold text-foreground mb-1">{value}</p>
        <p className="text-xs text-muted-foreground">{subtitle}</p>
    </motion.div>
);

export default HealthTracker;
