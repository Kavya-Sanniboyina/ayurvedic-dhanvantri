"""
FastAPI Backend Server for Aura Vitality Guide
Handles ML-based medicine scanning and visual diagnosis
"""

from fastapi import FastAPI, File, UploadFile, HTTPException, Query, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn
from typing import Optional
import base64
import io
from PIL import Image, ImageOps
import numpy as np
import os
import json
from dotenv import load_dotenv

# Load environment variables
# Load environment variables
from pathlib import Path
load_dotenv()

# Also load from root .env (overriding local placeholders if needed)
root_env_path = Path(__file__).resolve().parent.parent.parent / ".env"
if root_env_path.exists():
    print(f"Loading root .env from: {root_env_path}")
    load_dotenv(dotenv_path=root_env_path, override=True)

import warnings
warnings.filterwarnings("ignore", category=UserWarning)

# Import ML models with error handling
try:
    from ml_models.medicine_scanner import MedicineScannerModel
except Exception as e:
    print(f"Warning: Could not import MedicineScannerModel: {e}")
    MedicineScannerModel = None

try:
    print("Loading VisualDiagnosisModel...")
    from ml_models.visual_diagnosis import VisualDiagnosisModel
    print("Successfully imported VisualDiagnosisModel")
except Exception as e:
    import traceback
    print(f"Warning: Could not import VisualDiagnosisModel: {e}")
    traceback.print_exc()


try:
    print("Loading DhanvantariChatbot...")
    from ml_models.chatbot import DhanvantariChatbot
except Exception as e:
    print(f"Warning: Could not import DhanvantariChatbot: {e}")
    DhanvantariChatbot = None

from services.email_service import EmailService
email_service = EmailService()



from services.ayurvedic_remedies import AyurvedicRemedyService

app = FastAPI(title="Aura Vitality Guide Backend", version="1.0.0")

# CORS Configuration - Allow frontend to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Allow all origins for production/deployment
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize ML Models (with error handling)
if MedicineScannerModel:
    try:
        medicine_scanner = MedicineScannerModel()
    except Exception as e:
        print(f"Warning: Could not initialize MedicineScannerModel: {e}")
        print("Server will continue but medicine scanning may be limited.")
        medicine_scanner = None
else:
    print("MedicineScannerModel not available. Using fallback methods.")
    medicine_scanner = None

if VisualDiagnosisModel:
    try:
        visual_diagnosis = VisualDiagnosisModel()
    except Exception as e:
        print(f"Warning: Could not initialize VisualDiagnosisModel: {e}")
        print("Server will continue but visual diagnosis may be limited.")
        visual_diagnosis = None
else:
    print("VisualDiagnosisModel not available. Using fallback methods.")
    print("VisualDiagnosisModel not available. Using fallback methods.")
    visual_diagnosis = None

if DhanvantariChatbot:
    try:
        chatbot = DhanvantariChatbot()
    except Exception as e:
        print(f"Warning: Could not initialize DhanvantariChatbot: {e}")
        chatbot = None
else:
    chatbot = None


remedy_service = AyurvedicRemedyService()


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "Aura Vitality Guide Backend",
        "version": "1.0.0"
    }


@app.get("/health")
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "models": {
            "medicine_scanner": medicine_scanner.is_loaded() if medicine_scanner else False,
            "visual_diagnosis": visual_diagnosis.is_loaded() if visual_diagnosis else False
        }
    }


@app.post("/api/v1/medicine/scan")
async def scan_medicine(file: UploadFile = File(...)):
    """
    Medicine Scanner Endpoint
    Accepts medicine package image and returns:
    - Identified medicine name
    - Usage & causes
    - Ayurvedic alternatives/remedies
    """
    if not medicine_scanner:
        raise HTTPException(
            status_code=503,
            detail="Medicine scanner model not available. Please check backend logs."
        )
    if hasattr(medicine_scanner, "is_loaded") and not medicine_scanner.is_loaded():
        raise HTTPException(
            status_code=503,
            detail=(
                "Medicine scanning is not available because neither OCR (Tesseract) nor an ML model is configured. "
                "Install Tesseract and set TESSERACT_CMD in backend .env, or train the medicine model."
            ),
        )
    
    try:
        # Validate file type
        if not file.content_type or not file.content_type.startswith('image/'):
            raise HTTPException(status_code=400, detail="File must be an image")
        
        # Read image
        image_bytes = await file.read()
        
        if len(image_bytes) == 0:
            raise HTTPException(status_code=400, detail="Empty image file")
        
        try:
            image = Image.open(io.BytesIO(image_bytes))
            # Handle EXIF orientation (Very important for phone uploads!)
            image = ImageOps.exif_transpose(image)
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Invalid image format: {str(e)}")
        
        # Convert to RGB if needed
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # Validate image size
        if image.size[0] < 50 or image.size[1] < 50:
            raise HTTPException(status_code=400, detail="Image too small. Please upload a larger image.")
        
        print(f"Processing medicine image: {image.size[0]}x{image.size[1]}, mode: {image.mode}")
        
        # Process with ML model
        result = await medicine_scanner.identify_medicine(image)
        
        print(f"Medicine identification result: {result.get('medicine_name')}, confidence: {result.get('confidence')}")
        
        # Get ayurvedic remedies
        if result.get('medicine_name') and result.get('medicine_name') not in ['Unknown', 'Incorrect Image Category']:
            remedies = remedy_service.get_medicine_remedies(
                result['medicine_name'],
                result.get('category', 'general'),
                extracted_dose=result.get('dosage', 'Standard')
            )
            result['ayurvedic_remedies'] = remedies
            
            # Additional Ayurvedic Context
            result['ayurvedic_context'] = {
                "dosha_focus": "Pitta/Kapha Balancing" if "Anti" in result.get('category', '') else "Tridoshic",
                "wellness_pillar": "Aushadha (Natural Medicine)",
                "note": "English medicines provide symptomatic relief, while these Ayurvedic alternatives focus on root-cause balance."
            }
            print(f"Found {len(remedies)} ayurvedic remedies with dosage analysis")
        
        # Save image for potential training (with a unique ID)
        import uuid
        scan_id = str(uuid.uuid4())
        save_path = os.path.join('data', 'temp_scans', f"{scan_id}.jpg")
        try:
            image.save(save_path)
            result['scan_id'] = scan_id
        except Exception as e:
            print(f"Warning: Could not save scan image: {e}")

        return JSONResponse(content=result)
    
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        error_trace = traceback.format_exc()
        print(f"Error processing medicine image: {error_trace}")
        raise HTTPException(status_code=500, detail=f"Error processing medicine image: {str(e)}")


@app.post("/api/v1/diagnosis/analyze")
async def analyze_visual_diagnosis(
    file: UploadFile = File(...),
    diagnosis_type: str = Query("skin")
):
    """
    Visual Diagnosis Endpoint
    Accepts images of skin, eyes, tongue, or nails and returns:
    - Detected conditions/diseases
    - Ayurvedic remedies and natural treatments
    - Recommendations
    """
    if not visual_diagnosis:
        raise HTTPException(
            status_code=503,
            detail="Visual diagnosis model not available. Please check backend logs."
        )
    
    try:
        # Validate file type
        if not file.content_type or not file.content_type.startswith('image/'):
            raise HTTPException(status_code=400, detail="File must be an image")
        
        # Validate diagnosis type
        valid_types = ["skin", "eye", "tongue", "nail"]
        if diagnosis_type not in valid_types:
            raise HTTPException(
                status_code=400,
                detail=f"diagnosis_type must be one of: {', '.join(valid_types)}"
            )
        
        # Read image
        image_bytes = await file.read()
        
        if len(image_bytes) == 0:
            raise HTTPException(status_code=400, detail="Empty image file")
        
        try:
            image = Image.open(io.BytesIO(image_bytes))
            # Handle EXIF orientation (Very important for phone uploads!)
            image = ImageOps.exif_transpose(image)
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Invalid image format: {str(e)}")
        
        # Convert to RGB if needed
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # Validate image size
        if image.size[0] < 50 or image.size[1] < 50:
            raise HTTPException(status_code=400, detail="Image too small. Please upload a larger image.")
        
        print(f"\n{'='*60}")
        print(f"🔍 VISUAL DIAGNOSIS REQUEST")
        print(f"Type: {diagnosis_type.upper()}")
        print(f"Image: {image.size[0]}x{image.size[1]}, mode: {image.mode}")
        print(f"{'='*60}")
        
        # Process with ML model
        result = await visual_diagnosis.analyze(image, diagnosis_type)
        
        print(f"✓ Analysis complete for {diagnosis_type}")
        print(f"  Method: {result.get('method', 'unknown')}")
        print(f"  Conditions: {[c['name'] for c in result.get('conditions', [])]}")
        print(f"  Confidence: {result.get('confidence', 0):.2%}")
        print(f"{'='*60}\n")
        
        # Get ayurvedic remedies for detected conditions
        if result.get('conditions'):
            # Check if all conditions are "healthy" (severity == "none")
            is_healthy = all(c.get('severity') == "none" for c in result['conditions'])
            
            if not is_healthy:
                remedies = []
                for condition in result['conditions']:
                    condition_remedies = remedy_service.get_condition_remedies(
                        condition['name'],
                        diagnosis_type
                    )
                    remedies.extend(condition_remedies)
                
                result['ayurvedic_remedies'] = remedies
                result['recommendations'] = remedy_service.get_recommendations(
                    result['conditions'],
                    diagnosis_type
                )
                print(f"Found {len(remedies)} ayurvedic remedies")
            else:
                result['ayurvedic_remedies'] = []
                result['recommendations'] = []
                print("Healthy state detected – suppressing remedies.")
        
        # Save image for potential training (with a unique ID)
        import uuid
        scan_id = str(uuid.uuid4())
        save_path = os.path.join('data', 'temp_scans', f"{scan_id}.jpg")
        try:
            image.save(save_path)
            result['scan_id'] = scan_id
        except Exception as e:
            print(f"Warning: Could not save scan image: {e}")

        return JSONResponse(content=result)
    
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        error_trace = traceback.format_exc()
        print(f"Error processing diagnosis image: {error_trace}")
        raise HTTPException(
            status_code=500,
            detail=f"Error processing diagnosis image: {str(e)}"
        )


@app.post("/api/v1/diagnosis/analyze-base64")
async def analyze_visual_diagnosis_base64(
    image_data: dict,
    diagnosis_type: str = "skin"
):
    """
    Visual Diagnosis Endpoint (Base64)
    Accepts base64 encoded image for easier frontend integration
    """
    if not visual_diagnosis:
        raise HTTPException(
            status_code=503,
            detail="Visual diagnosis model not available. Please check backend logs."
        )
    
    try:
        # Extract base64 data
        base64_str = image_data.get('image')
        if not base64_str:
            raise HTTPException(status_code=400, detail="image field required in base64 format")
        
        # Remove data URL prefix if present
        if ',' in base64_str:
            base64_str = base64_str.split(',')[1]
        
        # Decode base64
        image_bytes = base64.b64decode(base64_str)
        image = Image.open(io.BytesIO(image_bytes))
        
        # Convert to RGB if needed
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # Validate diagnosis type
        valid_types = ["skin", "eye", "tongue", "nail"]
        if diagnosis_type not in valid_types:
            raise HTTPException(
                status_code=400,
                detail=f"diagnosis_type must be one of: {', '.join(valid_types)}"
            )
        
        # Process with ML model
        result = await visual_diagnosis.analyze(image, diagnosis_type)
        
        # Get ayurvedic remedies
        if result.get('conditions'):
            is_healthy = all(c.get('severity') == "none" for c in result['conditions'])
            
            if not is_healthy:
                remedies = []
                for condition in result['conditions']:
                    condition_remedies = remedy_service.get_condition_remedies(
                        condition['name'],
                        diagnosis_type
                    )
                    remedies.extend(condition_remedies)
                
                result['ayurvedic_remedies'] = remedies
                result['recommendations'] = remedy_service.get_recommendations(
                    result['conditions'],
                    diagnosis_type
                )
            else:
                result['ayurvedic_remedies'] = []
                result['recommendations'] = []
        
        # Save image for potential training (with a unique ID)
        import uuid
        scan_id = str(uuid.uuid4())
        save_path = os.path.join('data', 'temp_scans', f"{scan_id}.jpg")
        try:
            image.save(save_path)
            result['scan_id'] = scan_id
        except Exception as e:
            print(f"Warning: Could not save scan image: {e}")

        return JSONResponse(content=result)
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing diagnosis image: {str(e)}"
        )



from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import List

class ChatMessage(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    messages: List[ChatMessage]
    language: str = "en"

@app.post("/api/v1/chat")
async def chat_endpoint(request: ChatRequest):
    """
    Local AI Chat Endpoint (Streaming)
    Compatible with OpenAI-style streaming format expected by frontend.
    """
    if not chatbot:
        raise HTTPException(status_code=503, detail="Chatbot service not initialized")

    async def event_generator():
        # Convert Pydantic models to dicts
        messages_dict = [{"role": m.role, "content": m.content} for m in request.messages]
        
        async for token in chatbot.generate_response_stream(messages_dict):
            # Format as OpenAI-style delta
            chunk = {
                "choices": [
                    {
                        "delta": {
                            "content": token
                        }
                    }
                ]
            }
            yield f"data: {json.dumps(chunk)}\n\n"
        
        yield "data: [DONE]\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")

class WellnessReportRequest(BaseModel):
    email: str
    streak_data: dict
    daily_log: dict

@app.post("/api/v1/notifications/send-report")
async def send_wellness_report(request: WellnessReportRequest):
    """
    Send daily wellness report to user's email
    """
    if not request.email:
         raise HTTPException(status_code=400, detail="Email is required")
         
    success = email_service.send_wellness_report(
        request.email,
        request.streak_data,
        request.daily_log
    )
    
    if success:
        return {"status": "success", "message": "Email sent"}
    else:
        # Don't fail the request completely if email fails (often config issue in local dev)
        return JSONResponse(
            status_code=500, 
            content={"status": "error", "message": "Failed to send email. Check backend logs and SMTP config."}
        )


@app.post("/api/v1/notifications/trigger-daily-updates")
async def trigger_daily_updates_batched(admin_key: str = Query(..., description="Simple admin key for protection")):
    """
    Trigger sending daily wellness reports to ALL registered users.
    This is designed to be called by a cron job or scheduled task.
    """
    # Simple security check (in production, use proper auth)
    if admin_key != "dhanvantari_admin_secret":
        raise HTTPException(status_code=403, detail="Unauthorized")

    users = db.get_all_users()
    results = {"total": len(users), "sent": 0, "failed": 0, "errors": []}
    
    today = date_type.today()
    
    for user in users:
        try:
            # 1. Gather Daily Stats
            water_logs = db.get_water_intake(user.user_id, today)
            water_count = sum(w.glasses for w in water_logs)
            
            sleep_logs = db.get_sleep_logs(user.user_id, end_date=today)
            # Get sleep record for 'last night' (which might be logged today)
            sleep_hours = 0
            if sleep_logs:
                sleep_hours = sleep_logs[-1].hours
                
            exercise_logs = db.get_exercise_entries(user.user_id, start_date=today, end_date=today)
            has_exercise = len(exercise_logs) > 0
            
            diet_logs = db.get_diet_entries(user.user_id, start_date=today, end_date=today)
            diet_followed = len(diet_logs) >= 3 # Simple logic: 3 meals logged
            
            # Simple streak calculation (mock logic for now as true streaks need complex query)
            streak_data = {
                "exercise": 5 if has_exercise else 0,
                "meditation": 3,
                "diet": 2 if diet_followed else 0
            }
            
            daily_log = {
                "date": today.isoformat(),
                "water": water_count,
                "sleep": sleep_hours,
                "exercise": has_exercise,
                "meditation": True, # Mock for now
                "dietFollowed": diet_followed
            }
            
            # 2. Send Email
            if email_service.send_wellness_report(user.email, streak_data, daily_log):
                results["sent"] += 1
            else:
                results["failed"] += 1
                
        except Exception as e:
            results["failed"] += 1
            results["errors"].append(f"User {user.email}: {str(e)}")
            
    return results


@app.post("/api/v1/medicine/feedback")
async def medicine_feedback(feedback: dict):
    """
    Feedback endpoint for medicine scanner.
    Moves the temporary scan to the training folder for the specified medicine.
    """
    scan_id = feedback.get('scan_id')
    correct_name = feedback.get('correct_name')
    
    if not scan_id or not correct_name:
        raise HTTPException(status_code=400, detail="scan_id and correct_name are required")
    
    temp_path = os.path.join('data', 'temp_scans', f"{scan_id}.jpg")
    if not os.path.exists(temp_path):
        raise HTTPException(status_code=404, detail="Scan not found or already processed")
    
    # Destination directory (clean name for folder)
    clean_name = "".join([c if c.isalnum() else "_" for c in correct_name]).strip("_")
    dest_dir = os.path.join('data', 'medicines', clean_name)
    os.makedirs(dest_dir, exist_ok=True)
    
    # Move file
    dest_path = os.path.join(dest_dir, f"{scan_id}.jpg")
    import shutil
    shutil.move(temp_path, dest_path)
    
    return {"status": "success", "message": f"Image added to training dataset for {correct_name}"}


@app.post("/api/v1/diagnosis/feedback")
async def diagnosis_feedback(feedback: dict):
    """
    Feedback endpoint for visual diagnosis.
    Moves the temporary scan to the training folder for the specified category and condition.
    """
    scan_id = feedback.get('scan_id')
    diagnosis_type = feedback.get('diagnosis_type') # skin, eye, tongue, nail
    correct_condition = feedback.get('correct_condition')
    
    if not all([scan_id, diagnosis_type, correct_condition]):
        raise HTTPException(status_code=400, detail="scan_id, diagnosis_type, and correct_condition are required")
    
    temp_path = os.path.join('data', 'temp_scans', f"{scan_id}.jpg")
    if not os.path.exists(temp_path):
        raise HTTPException(status_code=404, detail="Scan not found or already processed")
    
    # Map diagnosis type to data folder
    folder_map = {
        "skin": "skin_images",
        "eye": "eye_images",
        "tongue": "tongue_images",
        "nail": "nail_images"
    }
    
    folder_name = folder_map.get(diagnosis_type)
    if not folder_name:
        raise HTTPException(status_code=400, detail="Invalid diagnosis_type")
        
    # Destination directory
    clean_condition = "".join([c if c.isalnum() else "_" for c in correct_condition]).strip("_").title()
    dest_dir = os.path.join('data', folder_name, clean_condition)
    os.makedirs(dest_dir, exist_ok=True)
    
    # Move file
    dest_path = os.path.join(dest_dir, f"captured_{scan_id}.jpg")
    import shutil
    shutil.move(temp_path, dest_path)
    
    return {"status": "success", "message": f"Image added to {diagnosis_type} training dataset under {clean_condition}"}


# ==================== USER TRACKING ENDPOINTS ====================

from database import (
    db, UserProfile, DietPlan, DietEntry, ExercisePlan, ExerciseEntry,
    WaterIntake, SleepLog, HealthMetrics
)
from datetime import date as date_type

class UserRegistrationRequest(BaseModel):
    email: str
    full_name: str
    user_id: str

class LoginNotificationRequest(BaseModel):
    email: str
    name: str = "User"

@app.post("/api/v1/notifications/login")
async def notify_login(request: LoginNotificationRequest, background_tasks: BackgroundTasks):
    """
    Trigger login notification email. Also registers user if they don't exist in local DB.
    """
    # Auto-register if user doesn't exist in our JSON-based tracking DB
    # We use email as a lookup if user_id is unknown, but here we only have email
    users = db.get_all_users()
    user_exists = any(u.email == request.email for u in users)
    
    if not user_exists:
        try:
            # Create a simple profile
            new_user = UserProfile(
                user_id=request.email.replace("@", "_").replace(".", "_"), # Temporary ID
                email=request.email,
                full_name=request.name
            )
            db.add_user(new_user)
            print(f"DEBUG: Auto-registered user {request.email} during login ping")
        except Exception as e:
            print(f"Warning: Failed to auto-register user: {e}")

    background_tasks.add_task(
        email_service.send_login_notification,
        to_email=request.email,
        user_name=request.name
    )
    return {"status": "success"}

@app.post("/api/v1/users/register")
async def register_user(request: UserRegistrationRequest, background_tasks: BackgroundTasks):
    """
    Register a new user and send welcome email
    """
    try:
        # Create user profile
        user = UserProfile(
            user_id=request.user_id,
            email=request.email,
            full_name=request.full_name
        )
        db.add_user(user)
        
        # Send welcome email asynchronously
        background_tasks.add_task(
            email_service.send_welcome_email,
            to_email=request.email,
            user_name=request.full_name or "Friend"
        )
        
        return {
            "status": "success",
            "message": "User registered successfully (Welcome email queued)",
            "user": {
                "user_id": user.user_id,
                "email": user.email,
                "full_name": user.full_name
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error registering user: {str(e)}")


@app.get("/api/v1/users/{user_id}/profile")
async def get_user_profile(user_id: str):
    """Get user profile"""
    user = db.get_user(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@app.put("/api/v1/users/{user_id}/profile")
async def update_user_profile(user_id: str, profile: UserProfile):
    """Update user profile"""
    profile.user_id = user_id
    updated_user = db.add_user(profile)  # This will overwrite existing
    return {"status": "success", "user": updated_user}


# ==================== DIET TRACKING ====================

@app.post("/api/v1/users/{user_id}/diet/plans")
async def create_diet_plan(user_id: str, plan: DietPlan):
    """Create a new diet plan"""
    plan.user_id = user_id
    created_plan = db.add_diet_plan(plan)
    return {"status": "success", "plan": created_plan}


@app.get("/api/v1/users/{user_id}/diet/plans")
async def get_diet_plans(user_id: str):
    """Get all diet plans for a user"""
    plans = db.get_diet_plans(user_id)
    return {"status": "success", "plans": plans}


@app.post("/api/v1/users/{user_id}/diet/entries")
async def create_diet_entry(user_id: str, entry: DietEntry, background_tasks: BackgroundTasks):
    """Log a diet entry"""
    entry.user_id = user_id
    created_entry = db.add_diet_entry(entry)
    
    # Send encouragement email
    user = db.get_user(user_id)
    if user:
        background_tasks.add_task(
            email_service.send_health_reminder,
            to_email=user.email,
            user_name=user.full_name,
            reminder_type="diet",
            message="Great job logging your meal! Consistency is the key to healthy eating habits. 🌱"
        )
    
    return {"status": "success", "entry": created_entry}


@app.get("/api/v1/users/{user_id}/diet/entries")
async def get_diet_entries(
    user_id: str,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None
):
    """Get diet entries for a user"""
    start = date_type.fromisoformat(start_date) if start_date else None
    end = date_type.fromisoformat(end_date) if end_date else None
    entries = db.get_diet_entries(user_id, start, end)
    return {"status": "success", "entries": entries}


# ==================== EXERCISE TRACKING ====================

@app.post("/api/v1/users/{user_id}/exercise/plans")
async def create_exercise_plan(user_id: str, plan: ExercisePlan):
    """Create a new exercise plan"""
    plan.user_id = user_id
    created_plan = db.add_exercise_plan(plan)
    return {"status": "success", "plan": created_plan}


@app.get("/api/v1/users/{user_id}/exercise/plans")
async def get_exercise_plans(user_id: str):
    """Get all exercise plans for a user"""
    plans = db.get_exercise_plans(user_id)
    return {"status": "success", "plans": plans}


@app.post("/api/v1/users/{user_id}/exercise/entries")
async def create_exercise_entry(user_id: str, entry: ExerciseEntry):
    """Log an exercise entry"""
    entry.user_id = user_id
    created_entry = db.add_exercise_entry(entry)
    return {"status": "success", "entry": created_entry}


@app.get("/api/v1/users/{user_id}/exercise/entries")
async def get_exercise_entries(
    user_id: str,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None
):
    """Get exercise entries for a user"""
    start = date_type.fromisoformat(start_date) if start_date else None
    end = date_type.fromisoformat(end_date) if end_date else None
    entries = db.get_exercise_entries(user_id, start, end)
    return {"status": "success", "entries": entries}


# ==================== WATER INTAKE TRACKING ====================

@app.post("/api/v1/users/{user_id}/water")
async def log_water_intake(user_id: str, intake: WaterIntake):
    """Log water intake"""
    intake.user_id = user_id
    created_intake = db.add_water_intake(intake)
    return {"status": "success", "intake": created_intake}


@app.get("/api/v1/users/{user_id}/water")
async def get_water_intake(user_id: str, date: Optional[str] = None):
    """Get water intake for a user"""
    date_obj = date_type.fromisoformat(date) if date else None
    intakes = db.get_water_intake(user_id, date_obj)
    return {"status": "success", "intakes": intakes}


# ==================== SLEEP TRACKING ====================

@app.post("/api/v1/users/{user_id}/sleep")
async def log_sleep(user_id: str, log: SleepLog):
    """Log sleep data"""
    log.user_id = user_id
    created_log = db.add_sleep_log(log)
    return {"status": "success", "log": created_log}


@app.get("/api/v1/users/{user_id}/sleep")
async def get_sleep_logs(
    user_id: str,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None
):
    """Get sleep logs for a user"""
    start = date_type.fromisoformat(start_date) if start_date else None
    end = date_type.fromisoformat(end_date) if end_date else None
    logs = db.get_sleep_logs(user_id, start, end)
    return {"status": "success", "logs": logs}


# ==================== HEALTH METRICS TRACKING ====================

@app.post("/api/v1/users/{user_id}/health-metrics")
async def log_health_metrics(user_id: str, metrics: HealthMetrics):
    """Log health metrics"""
    metrics.user_id = user_id
    created_metrics = db.add_health_metrics(metrics)
    return {"status": "success", "metrics": created_metrics}


@app.get("/api/v1/users/{user_id}/health-metrics")
async def get_health_metrics(
    user_id: str,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None
):
    """Get health metrics for a user"""
    start = date_type.fromisoformat(start_date) if start_date else None
    end = date_type.fromisoformat(end_date) if end_date else None
    metrics = db.get_health_metrics(user_id, start, end)
    return {"status": "success", "metrics": metrics}


# ==================== DASHBOARD SUMMARY ====================

@app.get("/api/v1/users/{user_id}/dashboard")
async def get_dashboard_summary(user_id: str):
    """Get comprehensive dashboard summary for a user"""
    from datetime import datetime, timedelta
    
    today = date_type.today()
    week_ago = today - timedelta(days=7)
    
    # Get recent data
    diet_entries = db.get_diet_entries(user_id, week_ago, today)
    exercise_entries = db.get_exercise_entries(user_id, week_ago, today)
    water_intake = db.get_water_intake(user_id, today)
    sleep_logs = db.get_sleep_logs(user_id, week_ago, today)
    health_metrics = db.get_health_metrics(user_id, week_ago, today)
    
    # Calculate summaries
    total_exercises = len(exercise_entries)
    total_exercise_minutes = sum(e.duration_minutes for e in exercise_entries)
    avg_sleep = sum(s.hours for s in sleep_logs) / len(sleep_logs) if sleep_logs else 0
    today_water = sum(w.glasses for w in water_intake)
    
    return {
        "status": "success",
        "summary": {
            "diet": {
                "entries_this_week": len(diet_entries),
                "total_calories": sum(e.calories or 0 for e in diet_entries)
            },
            "exercise": {
                "sessions_this_week": total_exercises,
                "total_minutes": total_exercise_minutes,
                "calories_burned": sum(e.calories_burned or 0 for e in exercise_entries)
            },
            "water": {
                "today_glasses": today_water,
                "goal": 8
            },
            "sleep": {
                "average_hours": round(avg_sleep, 1),
                "logs_this_week": len(sleep_logs)
            },
            "health_metrics": {
                "latest": health_metrics[-1] if health_metrics else None,
                "count_this_week": len(health_metrics)
            }
        }
    }


# ==================== EMAIL NOTIFICATION ENDPOINTS ====================

class WeeklySummaryRequest(BaseModel):
    user_id: str

class GoalAchievementRequest(BaseModel):
    user_id: str
    goal_name: str
    achievement_details: str

class HealthReminderRequest(BaseModel):
    user_id: str
    reminder_type: str  # water, exercise, sleep, diet, meditation
    message: str

class CustomUpdateRequest(BaseModel):
    user_id: str  # or "all" to send to all users
    subject: str
    message: str
    cta_text: str = None
    cta_link: str = None

@app.post("/api/v1/users/{user_id}/send-weekly-summary")
async def send_weekly_summary_email(user_id: str):
    """
    Send weekly health summary email to a user
    """
    try:
        # Get user profile
        user = db.get_user_profile(user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        # Get dashboard summary
        summary = db.get_dashboard_summary(user_id)
        
        # Send email
        email_sent = email_service.send_weekly_summary(
            to_email=user.email,
            user_name=user.full_name,
            summary_data=summary
        )
        
        return {
            "status": "success",
            "email_sent": email_sent,
            "message": "Weekly summary email sent" if email_sent else "Email not sent (check SMTP config)"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/users/send-weekly-summary-all")
async def send_weekly_summary_to_all():
    """
    Send weekly summary to all registered users
    """
    try:
        users = db.get_all_users()
        sent_count = 0
        failed_count = 0
        
        for user in users:
            try:
                summary = db.get_dashboard_summary(user.user_id)
                email_sent = email_service.send_weekly_summary(
                    to_email=user.email,
                    user_name=user.full_name,
                    summary_data=summary
                )
                if email_sent:
                    sent_count += 1
                else:
                    failed_count += 1
            except Exception as e:
                print(f"Failed to send to {user.email}: {e}")
                failed_count += 1
        
        return {
            "status": "success",
            "total_users": len(users),
            "sent": sent_count,
            "failed": failed_count
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/users/{user_id}/send-goal-achievement")
async def send_goal_achievement_email(user_id: str, request: GoalAchievementRequest):
    """
    Send goal achievement congratulations email
    """
    try:
        user = db.get_user_profile(user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        email_sent = email_service.send_goal_achievement(
            to_email=user.email,
            user_name=user.full_name,
            goal_name=request.goal_name,
            achievement_details=request.achievement_details
        )
        
        return {
            "status": "success",
            "email_sent": email_sent,
            "message": "Goal achievement email sent" if email_sent else "Email not sent (check SMTP config)"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/users/{user_id}/send-health-reminder")
async def send_health_reminder_email(user_id: str, request: HealthReminderRequest):
    """
    Send health reminder email
    """
    try:
        user = db.get_user_profile(user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        email_sent = email_service.send_health_reminder(
            to_email=user.email,
            user_name=user.full_name,
            reminder_type=request.reminder_type,
            message=request.message
        )
        
        return {
            "status": "success",
            "email_sent": email_sent,
            "message": "Health reminder sent" if email_sent else "Email not sent (check SMTP config)"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/users/send-custom-update")
async def send_custom_update_email(request: CustomUpdateRequest):
    """
    Send custom update/announcement to user(s)
    """
    try:
        if request.user_id == "all":
            # Send to all users
            users = db.get_all_users()
            sent_count = 0
            failed_count = 0
            
            for user in users:
                try:
                    email_sent = email_service.send_custom_update(
                        to_email=user.email,
                        user_name=user.full_name,
                        subject=request.subject,
                        message=request.message,
                        cta_text=request.cta_text,
                        cta_link=request.cta_link
                    )
                    if email_sent:
                        sent_count += 1
                    else:
                        failed_count += 1
                except Exception as e:
                    print(f"Failed to send to {user.email}: {e}")
                    failed_count += 1
            
            return {
                "status": "success",
                "total_users": len(users),
                "sent": sent_count,
                "failed": failed_count
            }
        else:
            # Send to specific user
            user = db.get_user_profile(request.user_id)
            if not user:
                raise HTTPException(status_code=404, detail="User not found")
            
            email_sent = email_service.send_custom_update(
                to_email=user.email,
                user_name=user.full_name,
                subject=request.subject,
                message=request.message,
                cta_text=request.cta_text,
                cta_link=request.cta_link
            )
            
            return {
                "status": "success",
                "email_sent": email_sent,
                "message": "Custom update sent" if email_sent else "Email not sent (check SMTP config)"
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
@app.post("/api/v1/notifications/trigger-daily-updates")
async def trigger_daily_updates(admin_key: str = Query(...)):
    """
    Trigger daily wellness updates for all users.
    Requires an admin key for security.
    """
    if admin_key != "dhanvantari_admin_secret":
        raise HTTPException(status_code=403, detail="Invalid admin key")
    
    try:
        users = db.get_all_users()
        sent_count = 0
        failed_count = 0
        
        for user in users:
            try:
                # Get daily summary data
                summary = db.get_dashboard_summary(user.user_id)
                
                # Send wellness report
                email_sent = email_service.send_wellness_report(
                    to_email=user.email,
                    streak_data={"exercise": 5, "meditation": 3, "diet": 7}, # Placeholder for now
                    daily_log={
                        "date": date_type.today().strftime("%Y-%m-%d"),
                        "water": summary["water"]["average_glasses"],
                        "sleep": summary["sleep"]["average_hours"],
                        "exercise": summary["exercise"]["sessions_this_week"] > 0,
                        "meditation": True,
                        "dietFollowed": summary["diet"]["entries_this_week"] > 0
                    }
                )
                if email_sent:
                    sent_count += 1
                else:
                    failed_count += 1
            except Exception as e:
                print(f"Failed to process updates for {user.email}: {e}")
                failed_count += 1
        
        return {
            "status": "success",
            "total": len(users),
            "sent": sent_count,
            "failed": failed_count
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=False,
        log_level="info"
    )

