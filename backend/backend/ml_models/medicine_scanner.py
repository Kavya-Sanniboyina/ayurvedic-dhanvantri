"""
Medicine Scanner ML Model
Identifies medicines from package images using trained CNN model and OCR
"""

import os
import numpy as np
from PIL import Image
import pytesseract
from PIL import Image, ImageEnhance, ImageFilter
from typing import Dict, Optional, List
import re
import json
import shutil
import difflib

# If Tesseract is installed but not on PATH, set it explicitly via env or common paths.
_tesseract_cmd = os.environ.get("TESSERACT_CMD")

# Common Windows installation paths for Tesseract
_common_windows_paths = [
    r"C:\Program Files\Tesseract-OCR\tesseract.exe",
    r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
    os.path.expanduser(r"~\AppData\Local\Tesseract-OCR\tesseract.exe")
]

if not _tesseract_cmd:
    for path in _common_windows_paths:
        if os.path.exists(path):
            _tesseract_cmd = path
            break

if _tesseract_cmd:
    try:
        pytesseract.pytesseract.tesseract_cmd = _tesseract_cmd
    except Exception:
        pass

# Try to import ML libraries
torch = None
transforms = None
models = None
ML_AVAILABLE = False
try:
    import torch
    import torchvision.transforms as transforms
    from torchvision import models
    # Test if torch actually works (DLL loading issue on Windows)
    _ = torch.device('cpu')
    ML_AVAILABLE = True
except Exception as e:
    ML_AVAILABLE = False
    print(f"Warning: PyTorch not available ({type(e).__name__}). Using OCR-only mode.")
    print(f"Error details: {str(e)}")


class MedicineScannerModel:
    """Medicine identification model using trained CNN and OCR"""
    
    def __init__(self):
        self.model_loaded = False
        self.model = None
        self.device = None
        self.label_mapping = {}
        self.medicine_database = self._load_medicine_database()
        self.ocr_available = self._check_ocr_available()
        self.last_ocr_error: Optional[str] = None
        
        # Try to load ML model if available
        if ML_AVAILABLE:
            try:
                self.device = torch.device('cpu')
                print(f"MedicineScannerModel forcing device: {self.device}")
                self._load_model()
            except Exception as e:
                print(f"Could not load ML model: {e}. Using OCR-only mode.")
                self.model_loaded = False
                self.model = None

    def _check_ocr_available(self) -> bool:
        """Check whether Tesseract OCR is available on this machine."""
        # 1) If user configured a direct path, it must exist
        cmd = getattr(pytesseract.pytesseract, "tesseract_cmd", None)
        print(f"DEBUG: Checking Tesseract at: {cmd}")
        if cmd and isinstance(cmd, str) and cmd.strip():
            if os.path.exists(cmd):
                print(f"OK: Tesseract found at: {cmd}")
                return True
            print(f"FAILED: TESSERACT_CMD is set but does not exist: {cmd}")
            # Try to search common paths if configured one fails
        
        # 2) Search common paths if not found
        for path in _common_windows_paths:
            if os.path.exists(path):
                pytesseract.pytesseract.tesseract_cmd = path
                print(f"OK: Tesseract found in common path: {path}")
                return True

        # 3) Otherwise, require it on PATH
        if shutil.which("tesseract") is not None:
            print("OK: Tesseract found on system PATH")
            return True

        print("CRITICAL: Tesseract NOT found. OCR features will be disabled.")
        print("To fix: Install Tesseract-OCR and set TESSERACT_CMD in .env")
        return False
    
    def _load_medicine_database(self) -> Dict:
        """Load medicine database by scanning folders and merging with hardcoded knowledge"""
        # 1. Start with hardcoded knowledge base
        db = {
            "paracetamol": {
                "name": "Paracetamol",
                "category": "Pain & Fever",
                "uses": "Fever, headache, body pain",
                "common_names": ["paracetamol", "acetaminophen", "tylenol", "crocin", "dolo", "p-650", "calpol", "panadol", "fevadol", "metacin", "p-500", "p-650", "paracetemol"]
            },
            "ibuprofen": {
                "name": "Ibuprofen",
                "category": "NSAID (Pain/Inflammation)",
                "uses": "Swelling, muscle pain, arthritis, fever",
                "common_names": ["ibuprofen", "advil", "motrin", "brufen", "combiflam", "flexon", "nurofen"]
            },
            "amoxicillin": {
                "name": "Amoxicillin",
                "category": "Antibiotic",
                "uses": "Bacterial infections of ear, nose, throat",
                "common_names": ["amoxicillin", "amoxil", "mox", "novamox", "augumentin", "clavum", "almox"]
            },
            "citrigen": {
                "name": "Citrigen",
                "category": "Allergy Relief",
                "uses": "Common cold, allergies, sneezing",
                "common_names": ["citrigen", "cetirizine", "okacet", "zecet", "alerid", "zyrtec", "cetcip"]
            },
            "claritin": {
                "name": "Claritin",
                "category": "Antihistamine",
                "uses": "Seasonal allergies, hay fever",
                "common_names": ["claritin", "loratadine", "lorfast"]
            },
            "saridon": {
                "name": "Saridon",
                "category": "Pain & Headache",
                "uses": "Severe headache, toothache, body pain",
                "common_names": ["saridon", "anacin", "dart"]
            },
            "digene": {
                "name": "Digene",
                "category": "Antacid & Gastric",
                "uses": "Acidity, gas, indigestion, heart burn",
                "common_names": ["digene", "gelusil", "eno", "pink syrup", "antacid tablet"]
            },
            "vicks": {
                "name": "Vicks Vaporub",
                "category": "Cold & Congestion",
                "uses": "Cough, cold, chest congestion, headache",
                "common_names": ["vicks", "vaporub", "amrutanjan", "zandu balm", "iodex", "tiger balm"]
            },
            "strepsils": {
                "name": "Strepsils",
                "category": "Throat Care",
                "uses": "Sore throat, cough, throat irritation",
                "common_names": ["strepsils", "koflet", "alex", "cofsils", "vicks lozenges"]
            },
            "aspirin": {
                "name": "Aspirin",
                "category": "Cardiac / Pain",
                "uses": "Heart health, pain, inflammation, blood thinner",
                "common_names": ["aspirin", "ecosprin", "disprin", "bayer", "lowplat"]
            },
            "metformin": {
                "name": "Metformin",
                "category": "Diabetes Management",
                "uses": "Type 2 diabetes, high blood sugar",
                "common_names": ["metformin", "glycomet", "glyciphage", "janumet", "galvus", "obimet"]
            },
            "benadryl": {
                "name": "Benadryl",
                "category": "Cough & Allergy",
                "uses": "Dry cough, sneezing, runny nose, allergy",
                "common_names": ["benadryl", "diphenhydramine", "phensedyl", "grilinctus", "ascoril", "tussq"]
            },
            "volini": {
                "name": "Volini",
                "category": "Muscle Pain Relief",
                "uses": "Back pain, joint pain, sprain, neck pain",
                "common_names": ["volini", "moov", "fast relief", "diclofenac", "omnigel"]
            },
            "limcee": {
                "name": "Limcee",
                "category": "Vitamin Supplement",
                "uses": "Vitamin C deficiency, immunity",
                "common_names": ["limcee", "celin", "sukcee", "vitamin c"]
            },
            "shelcal": {
                "name": "Shelcal",
                "category": "Calcium Supplement",
                "uses": "Bone health, calcium deficiency",
                "common_names": ["shelcal", "cipcal", "ostocalcium", "calcium tablet"]
            },
            "megatin": {
                "name": "Megatin",
                "category": "Multivitamin & Energy",
                "uses": "Nutritional deficiencies, physical fatigue, stress",
                "common_names": ["megatin", "megaton", "megatin softgel", "megatin gold", "multivitamin capsule", "energy supplement", "mega", "megat"]
            },
            "pan-d": {
                "name": "Pan-D",
                "category": "Antacid / Anti-emetic",
                "uses": "Acidity, gas, nausea, vomiting, stomach ulcer",
                "common_names": ["pan-d", "pantop-d", "pantop-dsr", "pan-dsr", "domperidone", "pantoprazole d"]
            },
            "zinetac": {
                "name": "Zinetac",
                "category": "H2 Blocker (Acidity)",
                "uses": "Acid reflux, heart burn, stomach acid",
                "common_names": ["zinetac", "ranitidine", "aciloc", "histac"]
            },
            "crocin": {
                "name": "Crocin",
                "category": "Pain & Fever",
                "uses": "Fever, headache, cold symptoms",
                "common_names": ["crocin", "metacin", "p-500", "p-650", "paracetamol", "paracetemol"]
            },
            "zincovit": {
                "name": "Zincovit",
                "category": "Multivitamin & Mineral",
                "uses": "Immunity, nutritional supplement, recovery",
                "common_names": ["zincovit", "zinconia", "vitomin", "multivitamin tablet"]
            },
            "combiflam": {
                "name": "Combiflam",
                "category": "Pain / Anti-inflammatory",
                "uses": "Muscle pain, joint pain, dental pain",
                "common_names": ["combiflam", "ibugesic plus", "flexon"]
            },
            "becosules": {
                "name": "Becosules",
                "category": "Vitamin B-Complex",
                "uses": "Mouth ulcers, energy booster, vitamin deficiency",
                "common_names": ["becosules", "bevon", "b-complex", "polybion"]
            },
            "dolo": {
                "name": "Dolo 650",
                "category": "Antipyretic / Pain",
                "uses": "Fever control, body ache, severe cold",
                "common_names": ["dolo", "dolo 650", "dolo650", "calpol 650", "paracetamol"]
            },
            "vicks_action_500": {
                "name": "Vicks Action 500",
                "category": "Cold & Relief",
                "uses": "Common cold, cough, headache",
                "common_names": ["vicks action", "vicks action 500", "action 500"]
            },
            "azithromycin": {
                "name": "Azithromycin",
                "category": "Antibiotic",
                "uses": "Respiratory infections, skin infections",
                "common_names": ["azithromycin", "azithral", "zee", "azee", "azith"]
            },
            "telma": {
                "name": "Telma (Telmisartan)",
                "category": "Blood Pressure",
                "uses": "High blood pressure, heart health",
                "common_names": ["telma", "telmisartan", "telmikind", "telsar", "telmed"]
            },
            "neurobion": {
                "name": "Neurobion",
                "category": "B-Complex Vitamin",
                "uses": "Nerve health, numbness, weakness",
                "common_names": ["neurobion", "neurobion forte", "b-complex"]
            },
            "pantop": {
                "name": "Pantop (Pantoprazole)",
                "category": "Antacid",
                "uses": "Stomach acid, reflux, ulcers",
                "common_names": ["pantop", "pantoprazole", "pantocid", "pan 40", "pantosec"]
            },
            "allegra": {
                "name": "Allegra",
                "category": "Antihistamine",
                "uses": "Allergies, sneezing, watery eyes",
                "common_names": ["allegra", "fexofenadine", "allegix", "fexo"]
            },
            "metrogyl": {
                "name": "Metrogyl",
                "category": "Anti-infective",
                "uses": "Stomach infections, loose motion, dental infections",
                "common_names": ["metrozyl", "metrogyl", "flagyl", "metronidazole"]
            },
            "taxim_o": {
                "name": "Taxim-O",
                "category": "Antibiotic",
                "uses": "Fever, ear infections, throat infections",
                "common_names": ["taxim o", "taximo", "cefixime", "zifi", "ceftas"]
            },
            "loperamide": {
                "name": "Loperamide",
                "category": "Anti-diarrheal",
                "uses": "Loose motion, diarrhea, stomach cramps",
                "common_names": ["loperamide", "imodium", "lopamide", "stoper"]
            },
            "amlodipine": {
                "name": "Amlodipine",
                "category": "Blood Pressure",
                "uses": "High blood pressure, heart protection",
                "common_names": ["amlodipine", "amlokind", "amlovas", "stamlo"]
            },
            "atorvastatin": {
                "name": "Atorvastatin",
                "category": "Cholesterol Management",
                "uses": "High cholesterol, heart health",
                "common_names": ["atorvastatin", "lipitor", "atorva", "tonact"]
            },
            "omeprazole": {
                "name": "Omeprazole",
                "category": "Antacid",
                "uses": "Acidity, heartburn, stomach ulcers",
                "common_names": ["omeprazole", "omez", "prilosec", "omiz"]
            },
            "voveran": {
                "name": "Voveran",
                "category": "Pain / inflammation",
                "uses": "Severe pain, joint pain, swelling",
                "common_names": ["voveran", "diclofenac", "dynapar"]
            },
            "levocetirizine": {
                "name": "Levocetirizine",
                "category": "Allergy Relief",
                "uses": "Hay fever, allergic rhinitis, hives",
                "common_names": ["levocet", "levocetirizine", "l-hist", "vozcet", "tecrizine"]
            },
            "montelukast": {
                "name": "Montelukast",
                "category": "Asthma / Allergy",
                "uses": "Prevention of asthma, seasonal allergies",
                "common_names": ["montair", "montek", "montina", "telekast", "singulair", "montemac"]
            },
            "azithral": {
                "name": "Azithral",
                "category": "Antibiotic",
                "uses": "Severe bacterial infections",
                "common_names": ["azithral", "azithromycin", "azee"]
            },
            "af_400": {
                "name": "AF 400 Tablet",
                "category": "Antifungal",
                "uses": "Fungal infections (fluconazole)",
                "common_names": ["af_400_tablet", "af_200", "af_300", "af_50", "fluconazole"]
            },
            "aceclo": {
                "name": "Aceclo Tablet",
                "category": "Pain Killer (NSAID)",
                "uses": "Joint pain, inflammation, swelling",
                "common_names": ["aceclo_sr_tablet", "aceclo-mr_tablet", "aceclofenac"]
            },
            "acenomac": {
                "name": "Acenomac",
                "category": "Anticoagulant",
                "uses": "Prevent blood clots (Acenocoumarol)",
                "common_names": ["acenomac_2_tablet", "acenomac_4mg_tablet"]
            },
            "atm_500": {
                "name": "ATM 500 Tablet",
                "category": "Antibiotic (Azithromycin)",
                "uses": "Bacterial infections, typhoid, respiratory infections",
                "common_names": ["atm_500_tablet", "azithromycin"]
            },
            "acentio": {
                "name": "Acentio",
                "category": "Gastrointestinal",
                "uses": "Stomach issues, acid reflux",
                "common_names": ["acentio_p_tablet", "acentio_mr_tablet"]
            },
            "acegaba": {
                "name": "Acegaba",
                "category": "Neuropathic Pain",
                "uses": "Nerve pain, shingles, seizures",
                "common_names": ["acegaba_100_capsule", "acegaba_300_capsule", "gabapentin"]
            }
        }
        
        # 2. Dynamically scan data/medicines/ folders and add to DB
        try:
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            med_data_path = os.path.join(base_dir, 'data', 'medicines')
            
            if os.path.exists(med_data_path):
                folders = [f for f in os.listdir(med_data_path) if os.path.isdir(os.path.join(med_data_path, f))]
                for folder in folders:
                    clean_name = folder.strip().replace('_', ' ')
                    key = folder.lower()
                    
                    # If not already in DB, add it
                    if key not in db:
                        db[key] = {
                            "name": clean_name,
                            "category": "Recognized from Dataset",
                            "uses": "Use as directed by healthcare provider.",
                            "common_names": [clean_name.lower(), folder.lower()]
                        }
                    else:
                        # Ensure the folder name itself is in common_names for better matching
                        if folder.lower() not in db[key]["common_names"]:
                            db[key]["common_names"].append(folder.lower())
                
                print(f"DEBUG: Dynamic DB scan added/updated {len(folders)} classes from disk.")
        except Exception as e:
            print(f"Warning: Could not scan dynamic medicine database: {e}")
            
        return db
    
    def _load_model(self):
        """Load trained medicine recognition model"""
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        model_path = os.path.join(base_dir, 'models', 'medicine_model_final.pth')
        labels_path = os.path.join(base_dir, 'models', 'medicine_model_labels.json')
        
        print(f"DEBUG: Attempting to load medicine model from: {model_path}")
        
        if not os.path.exists(model_path):
            print(f"Trained model not found at {model_path}. Using OCR-only mode.")
            print("Run train_medicine_model.py to train a model first.")
            return
        
        try:
            # Load label mapping
            if os.path.exists(labels_path):
                with open(labels_path, 'r') as f:
                    self.label_mapping = json.load(f)
            
            # Load model
            checkpoint = torch.load(model_path, map_location=self.device, weights_only=False)
            state_dict = checkpoint.get('model_state_dict', checkpoint)
            
            # Create model architecture
            num_classes = len(self.label_mapping) if self.label_mapping else checkpoint.get('num_classes', 10)
            self.model = models.resnet18(weights=None)
            num_features = self.model.fc.in_features
            
            # Determine architecture from checkpoint keys
            is_sequential = any(k.startswith('fc.1.') or k.startswith('fc.3.') for k in state_dict.keys())
            
            if is_sequential:
                self.model.fc = torch.nn.Sequential(
                    torch.nn.Dropout(0.3),
                    torch.nn.Linear(num_features, 256),
                    torch.nn.ReLU(),
                    torch.nn.Linear(256, num_classes)
                )
            else:
                self.model.fc = torch.nn.Linear(num_features, num_classes)
            
            # Load weights
            self.model.load_state_dict(state_dict)
            self.model.to(self.device).eval()
            self.model_loaded = True
            
            print(f"Loaded medicine model with {num_classes} classes (Sequential: {is_sequential})")
        except Exception as e:
            print(f"Error loading model: {e}. Using OCR-only mode.")
            self.model_loaded = False
    
    def is_loaded(self) -> bool:
        """Check if model is loaded"""
        return bool(self.model_loaded) or bool(self.ocr_available)
    
    async def identify_medicine(self, image: Image.Image) -> Dict:
        """
        Identify medicine from image using both ML and OCR, then arbitrate.
        """
        try:
            # PHASE 0: Image Quality Pre-Check (Strictly prevent noise/dark predictions)
            img_np = np.array(image.convert('L')) 
            avg_brightness = np.mean(img_np)
            pixel_variance = np.var(img_np) 
            max_brightness = np.max(img_np)
            
            print(f"DEBUG Capture: Brightness: {avg_brightness:.1f}, Max: {max_brightness}, Variance: {pixel_variance:.1f}")

            # REJECTION CRITERIA (Strictly refined for mobile camera usage):
            # 1. Too Dark: avg < 45 OR max pixel < 100 (means the image is heavily underexposed)
            # 2. Too Flat/Noisy: Variance < 600 means no distinct edges/text found
            if avg_brightness < 45 or max_brightness < 100 or pixel_variance < 600:
                 medicine_name = "Not a Medicine"
                 ocr_error = "The image is too dark or blurry. Please use better lighting and ensure the medicine name is clearly visible."
                 if avg_brightness < 45 or max_brightness < 100:
                     ocr_error = "The image is too dark. 💡 Please turn on a light or use your flash."
                 elif pixel_variance < 600:
                     ocr_error = "The image lacks detail or is out of focus. 🔍 Please hold the camera steady."

                 print(f"REJECTED quality: B={avg_brightness:.1f}, M={max_brightness}, V={pixel_variance:.1f}")
                 return {
                    "medicine_name": "Unknown",
                    "confidence": 0.0,
                    "dosage": "N/A",
                    "category": "N/A",
                    "uses": "N/A",
                    "extracted_text": "",
                    "method": "image_quality_check",
                    "error": ocr_error
                }

            # Phase 1: OCR Extraction & Matching (Very reliable if text is clear)
            extracted_text = ""
            extracted_dose = "Standard"
            ocr_match = {
                'name': 'Unknown Medicine',
                'confidence': 0.0
            }
            
            if self.ocr_available:
                extracted_text = self._extract_text(image)
                if extracted_text:
                    # VALIDATION: If we find almost no text or text that doesn't look like medicine
                    # but ML is very confident it's something else, we might have a wrong category.
                    # Or if searching for common "medicine-like" words fails.
                    medicine_keywords = ['mg', 'tablet', 'capsule', 'ml', 'dosage', 'exp', 'mfg', 'composition']
                    has_keywords = any(kw in extracted_text.lower() for kw in medicine_keywords)
                    
                    if not has_keywords and len(extracted_text.split()) < 3:
                         # Potentially not a medicine
                         pass # We'll let the arbitration handle it
                    
                    # Try to extract dose (e.g., 500mg, 10mg, 650)
                    dose_match = re.search(r'(\d+)\s*(mg|g|ml|mcg)', extracted_text, re.IGNORECASE)
                    if dose_match:
                        extracted_dose = f"{dose_match.group(1)}{dose_match.group(2).lower()}"
                    else:
                        # Check for standalone numbers that might be dose like 650 (Dolo 650)
                        num_matches = re.findall(r'\b(500|650|100|250|10|20|40|80)\b', extracted_text)
                        if num_matches:
                            extracted_dose = f"{num_matches[0]}mg" # Assume mg for standalone numbers

                    ocr_match = self._match_medicine(extracted_text)
            else:
                ocr_error = "Tesseract OCR not configured."

            # Phase 2: ML Prediction (Deep learning visual classification)
            ml_result = None
            if ML_AVAILABLE and self.model_loaded and self.model is not None:
                ml_result = await self._ml_predict(image)
            
            # Phase 3: Arbitration Logic (MORE STRICT to avoid wrong predictions)
            # Tier 1: OCR is the Gold Standard (High precision brand match)
            if ocr_match.get('confidence', 0) > 0.75:
                medicine_name = ocr_match['name']
                confidence = ocr_match['confidence']
                method = "ocr_high_conf"
            # Tier 2: OCR and ML Agree (Strongest Validation)
            elif ml_result and ml_result['confidence'] > 0.40 and ocr_match['name'].lower() == ml_result['name'].lower():
                medicine_name = ml_result['name']
                confidence = min(0.99, max(ml_result['confidence'], ocr_match.get('confidence', 0)) + 0.15)
                method = "verified_match"
            # Tier 3: ML Prediction only (Deep learning visual) - Strict Threshold
            elif ml_result and ml_result['confidence'] > 0.70:
                medicine_name = ml_result['name']
                # If OCR found SOMETHING else, but ML is strong, we check if OCR text is actually just noise
                if ocr_match.get('confidence', 0) > 0.4:
                     # Conflict! OCR says X, ML says Y. 
                     # If they conflict, we drop confidence significantly to warn the user
                     medicine_name = "Unidentified Medicine"
                     confidence = 0.3
                     method = "conflict_check"
                else:
                    confidence = ml_result['confidence']
                    method = "ml_visual"
            # Tier 4: Medium OCR match
            elif ocr_match.get('confidence', 0) > 0.50:
                medicine_name = ocr_match['name']
                confidence = ocr_match['confidence']
                method = "ocr_match"
            # Tier 5: Fallback for known medicines (Very Strict if no text found)
            elif ml_result and ml_result['confidence'] > 0.80 and not extracted_text:
                medicine_name = ml_result['name']
                confidence = ml_result['confidence']
                method = "ml_visual_only_strict"
            # Tier 6: Minimal Match - If no other option, but very careful
            elif ocr_match.get('name') != 'Unknown Medicine' and ocr_match.get('confidence', 0) > 0.3:
                medicine_name = ocr_match['name']
                confidence = ocr_match['confidence']
                method = "ocr_partial"
            # Tier 7: If we have ANY text but no match, keep it as Unidentified but with the text
            elif extracted_text:
                medicine_name = "Unidentified Medicine"
                confidence = 0.1
                method = "ocr_no_match"
            
            # Final check - if we have a match in database via OCR but none of tiers hit
            if medicine_name in ["Unidentified Medicine"] and ocr_match.get('name') != 'Unknown Medicine':
                 medicine_name = ocr_match['name']
                 confidence = ocr_match['confidence']
                 method = "ocr_final_fallback"

            # Get medicine details from database
            medicine_details = self._get_medicine_details(medicine_name)
            
            # If still unknown
            if medicine_name in ["Unknown", "Unknown Medicine", "Unidentified Medicine"] and not extracted_text:
                 ocr_error = self.last_ocr_error or ocr_error or "Could not find specific medicine in database. Ensure the label is clear."
            elif medicine_name == "Unidentified Medicine" and extracted_text:
                 ocr_error = "Medicine not recognized. The text was found but it doesn't match our current database."

            # CROSS-CATEGORY VALIDATION: Check if it's likely NOT a medicine
            text_len = len(extracted_text.strip())
            # Expanded keyword list - things that PROVE it's a medicine strip
            med_keywords = [
                'mg', 'tab', 'cap', 'lozenge', 'dose', 'ml', 'tablet', 'use', 'keep', 'manufacture', 
                'composition', 'exp', 'date', 'batch', 'pharm', 'ltd', 'pvt', 'store', 'suspension', 
                'drops', 'syrup', 'injection', 'iv', 'intravenous', 'im', 'intramuscular', 'ip', 
                'usp', 'bp', 'w/v', 'w/w', 'capsule', 'cream', 'gel', 'ointment', 'spray', 'inhaler',
                'schedule', 'prescription', 'caution', 'warning', 'dosage', 'contains', 'active'
            ]
            has_med_keywords = any(kw in extracted_text.lower() for kw in med_keywords)
            
            # Check if we ALREADY found a solid match in the database
            # If the name is in the DB and confidence is > 0.4, we don't call it "Not a medicine"
            is_valid_match = medicine_name not in ["Unknown", "Unknown Medicine", "Unidentified Medicine", "Nothing Detected"] and confidence > 0.35
            
            is_suspicious = False
            
            # 1. Blank/Empty Check
            if text_len < 3 and not is_valid_match and (not ml_result or ml_result['confidence'] < 0.4):
                 medicine_name = "Not a Medicine"
                 ocr_error = "Please scan a valid medicine package. Image is too unclear or blank."
                 is_suspicious = True
                 method = "image_quality_check"
                 confidence = 0.0
            
            # 2. Random Object Check (Strictly for when we have text but NO match and NO keywords)
            elif text_len > 8 and not has_med_keywords and not is_valid_match and (not ml_result or ml_result['confidence'] < 0.5):
                 # If we have text but it's nothing like a medicine AND we didn't find a brand name in DB
                 medicine_name = "Not a Medicine"
                 ocr_error = "Please scan the correct image. This does not appear to be a medicine package."
                 is_suspicious = True
                 method = "category_validation"
                 confidence = 0.0
            
            # Check for "Nothing Detected" or "Empty Image"
            elif text_len == 0 and not is_valid_match and (not ml_result or ml_result['confidence'] < 0.3):
                medicine_name = "No Image Detected"
                ocr_error = "Could not detect any medicine or text. Ensure good lighting and center the label."
                method = "image_quality_check"
                confidence = 0.0
                is_suspicious = True

            # If we found a match, we clear the suspicion entirely
            if is_valid_match:
                is_suspicious = False
                ocr_error = None # Clear any previous OCR error if we have a match
            # Force clear details if it's not a valid medicine
            final_category = medicine_details.get('category', 'Unknown')
            final_uses = medicine_details.get('uses', 'Unknown')
            
            non_medicine_labels = ["Not a Medicine", "No Image Detected", "Incorrect Image Category", "Unknown", "Unknown Medicine"]
            if medicine_name in non_medicine_labels:
                 final_category = "N/A"
                 final_uses = "N/A"

            print(f"Final Selection: {medicine_name} ({method}) confidence: {confidence:.2f}, dose: {extracted_dose}")

            return {
                "medicine_name": medicine_name,
                "confidence": confidence,
                "dosage": extracted_dose,
                "category": final_category,
                "uses": final_uses,
                "extracted_text": extracted_text,
                "method": method,
                "error": ocr_error
            }
        
        except Exception as e:
            return {
                "medicine_name": None,
                "confidence": 0.0,
                "category": "Unknown",
                "uses": "Could not identify",
                "extracted_text": "",
                "error": str(e)
            }
    
    def _extract_text(self, image: Image.Image) -> str:
        """Extract text from medicine package using OCR with advanced preprocessing"""
        try:
            self.last_ocr_error = None
            
            # 1. Advanced Enhancement for Shiny Packaging
            import numpy as np
            import cv2
            from PIL import ImageOps
            
            # Convert to OpenCV format
            img_cv = np.array(image.convert('RGB'))
            img_cv = cv2.cvtColor(img_cv, cv2.COLOR_RGB2BGR)
            
            # Convert to grayscale
            gray = cv2.cvtColor(img_cv, cv2.COLOR_BGR2GRAY)
            
            # Deskew image
            def get_skew_angle(cv_img):
                # This is a simplified deskewing approach
                new_img = cv_img.copy()
                blur = cv2.GaussianBlur(new_img, (9, 9), 0)
                thresh = cv2.threshold(blur, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)[1]
                kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (30, 5))
                dilate = cv2.dilate(thresh, kernel, iterations=5)
                contours, _ = cv2.findContours(dilate, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
                if not contours:
                    return 0
                main_contour = max(contours, key=cv2.contourArea)
                rect = cv2.minAreaRect(main_contour)
                angle = rect[-1]
                if angle < -45:
                    angle = -(90 + angle)
                else:
                    angle = -angle
                return angle

            try:
                angle = get_skew_angle(gray)
                if abs(angle) > 1:
                    (h, w) = gray.shape[:2]
                    center = (w // 2, h // 2)
                    M = cv2.getRotationMatrix2D(center, angle, 1.0)
                    gray = cv2.warpAffine(gray, M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
            except Exception as e:
                print(f"Deskewing error: {e}")

            # Resize logic: Cap maximum dimension to avoid massive processing time
            h, w = gray.shape[:2]
            max_dim = 1024
            scale = 1.0
            if max(h, w) > max_dim:
                scale = max_dim / max(h, w)
                gray = cv2.resize(gray, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)

            # Contrast Enhancement (CLAHE) - Fast and effective
            clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
            gray = clahe.apply(gray)
            
            # Simple Denoising (Gaussian) instead of Bilateral (which is very slow)
            gray = cv2.GaussianBlur(gray, (5, 5), 0)
            
            # Thresholding
            thresh_gauss = cv2.adaptiveThreshold(
                gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
                cv2.THRESH_BINARY, 11, 2
            )
            
            # Try multiple OCR configurations for best results
            ocr_configs = [
                '--oem 3 --psm 6',  # Assume single block of text
                '--oem 3 --psm 3',  # Fully automatic (default)
                '--oem 3 --psm 11'  # Sparse text, find as much as possible
            ]
            
            best_text = ""
            for config in ocr_configs:
                try:
                    text_pass = pytesseract.image_to_string(pil_img, lang='eng', config=config)
                    if len(text_pass.strip()) > len(best_text.strip()):
                        best_text = text_pass
                except Exception:
                    continue
            
            full_text = best_text
                 
            # If all passes failed to get substantial text, try raw gray image
            if len(full_text.strip()) < 5:
                 try:
                     # Try the raw gray image with different PSM
                     pil_gray = Image.fromarray(gray)
                     full_text = pytesseract.image_to_string(pil_gray, lang='eng', config='--oem 3 --psm 3')
                 except Exception:
                     pass
            
            # Combine and clean logic removed (no longer combining 4 passes)
            
            # Normalize common OCR errors
            full_text = full_text.replace('|', 'I').replace('0', 'O').replace('1', 'I')
            
            # Clean up text - keep numbers for dosage matching
            full_text = re.sub(r'[^a-zA-Z0-9\s.,mg]', ' ', full_text)
            full_text = re.sub(r'\s+', ' ', full_text).strip()
            
            print(f"OCR extracted text (cleaned): {full_text[:200]}...")
            
            return full_text
        
        except Exception as e:
            self.last_ocr_error = str(e)
            print(f"OCR Error: {e}")
            return ""

    
    def _match_medicine(self, text: str) -> Dict:
        """Match extracted text to medicine database with improved fuzzy logic"""
        # 1. Clean and normalize the text
        text_lower = text.lower()
        # Remove common dosage patterns like 500mg, 650, 10ml etc for better brand matching
        text_clean = re.sub(r'\d+\s*(mg|g|ml|l|mcg)\b', ' ', text_lower)
        text_clean = re.sub(r'\b\d+\b', ' ', text_clean)
        text_clean = re.sub(r'\s+', ' ', text_clean).strip()
        
        words = text_clean.split()
        
        best_match = None
        best_confidence = 0.0
        
        # Helper to normalize for common typos
        def normalize_brand(s):
            return s.lower().replace('0', 'o').replace('1', 'i').replace('5', 's').replace('8', 'b').replace('-', '').replace(' ', '')

        norm_text = normalize_brand(text_lower)
        print(f"DEBUG: Matching against normalize text: {norm_text[:100]}...")

        # Tier 0: Primary ID / Name Match (Highest Priority - Exact Word Match)
        for medicine_id, medicine_data in self.medicine_database.items():
            primary_name = medicine_data['name'].lower()
            # Check for exact word match in the text
            if re.search(r'\b' + re.escape(primary_name) + r'\b', text_lower) and len(primary_name) > 3:
                 conf = 0.98
                 if conf > best_confidence:
                    best_confidence = conf
                    best_match = {
                        'name': medicine_data['name'],
                        'category': medicine_data.get('category', 'Unknown'),
                        'uses': medicine_data.get('uses', 'Unknown'),
                        'confidence': conf
                    }
                    print(f"DEBUG: Found Tier 0 Exact Match: {best_match['name']}")

        # Tier 0.5: Primary Substring Match (Strong)
        if not best_match or best_confidence < 0.9:
            for medicine_id, medicine_data in self.medicine_database.items():
                primary_name = medicine_data['name'].lower()
                if primary_name in norm_text and len(primary_name) > 3:
                     conf = 0.95
                     if conf > best_confidence:
                        best_confidence = conf
                        best_match = {
                            'name': medicine_data['name'],
                            'category': medicine_data.get('category', 'Unknown'),
                            'uses': medicine_data.get('uses', 'Unknown'),
                            'confidence': conf
                        }
                        print(f"DEBUG: Found Tier 0.5 Substring Match: {best_match['name']}")

        # Tier 1: Brand Substring Match (Very Strong)
        for medicine_id, medicine_data in self.medicine_database.items():
            for brand_name in medicine_data.get('common_names', []):
                brand_norm = normalize_brand(brand_name)
                # Check if brand name is in the text (using normalized versions)
                if brand_norm in normalize_brand(text_lower):
                    # Confidence based on length and match quality
                    conf = min(0.99, 0.88 + (len(brand_name) * 0.005))
                    if conf > best_confidence:
                        best_confidence = conf
                        best_match = {
                            'name': medicine_data['name'],
                            'category': medicine_data['category'],
                            'uses': medicine_data['uses'],
                            'confidence': conf
                        }

        # Tier 2: Sequence Matcher for multi-word brands or typos
        if not best_match or best_confidence < 0.9:
            # Create sliding window candidates (1-3 words)
            candidates = words.copy()
            if len(words) > 1:
                candidates += [words[i] + " " + words[i+1] for i in range(len(words)-1)]
            if len(words) > 2:
                candidates += [words[i] + " " + words[i+1] + " " + words[i+2] for i in range(len(words)-2)]

            for medicine_id, medicine_data in self.medicine_database.items():
                for brand_name in medicine_data.get('common_names', []):
                    target = brand_name.lower()
                    
                    # Try difflib's close matches
                    matches = difflib.get_close_matches(target, candidates, n=1, cutoff=0.6)
                    if matches:
                        ratio = difflib.SequenceMatcher(None, target, matches[0]).ratio()
                        
                        # Bonus for starting with same letter or being very similar
                        if target.startswith(matches[0][0]):
                            ratio += 0.05
                            
                        conf = 0.5 + (ratio * 0.4)
                        if conf > best_confidence:
                            best_confidence = conf
                            best_match = {
                                'name': medicine_data['name'],
                                'category': medicine_data['category'],
                                'uses': medicine_data['uses'],
                                'confidence': min(0.95, conf)
                            }

        # Tier 3: Keyword heuristic (Deep search)
        if not best_match or best_confidence < 0.5:
             for medicine_id, medicine_data in self.medicine_database.items():
                brand_main = medicine_id.lower()
                # Check if any word in the text is a substantial part of the brand name
                for word in words:
                    if len(word) > 5 and word in brand_main:
                         conf = 0.45
                         if conf > best_confidence:
                            best_confidence = conf
                            best_match = {
                                'name': medicine_data['name'],
                                'category': medicine_data['category'],
                                'uses': medicine_data['uses'],
                                'confidence': conf
                            }

        return best_match or {
            'name': 'Unknown Medicine',
            'category': 'General Category',
            'uses': 'Could not identify reliably. Ensure label is upright and bright.',
            'confidence': 0.0
        }

    
    async def _ml_predict(self, image: Image.Image) -> Optional[Dict]:
        """Use trained ML model to predict medicine"""
        try:
            # Preprocess image
            image_size = 224
            # Use same normalization as training for consistency
            transform = transforms.Compose([
                transforms.Resize((image_size, image_size)),
                transforms.CenterCrop(image_size), # Use CenterCrop for inference
                transforms.ToTensor(),
                transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
            ])
            
            # Convert PIL to tensor
            img_tensor = transform(image).unsqueeze(0).to(self.device)
            
            # Predict
            with torch.no_grad():
                outputs = self.model(img_tensor)
                probabilities = torch.nn.functional.softmax(outputs[0], dim=0)
                confidence, predicted_idx = torch.max(probabilities, 0)
                
                confidence = confidence.item()
                predicted_idx = predicted_idx.item()
                
                # Get medicine name from label mapping
                if self.label_mapping and str(predicted_idx) in self.label_mapping:
                    medicine_name = self.label_mapping[str(predicted_idx)]
                elif predicted_idx < len(self.label_mapping):
                    medicine_name = list(self.label_mapping.values())[predicted_idx]
                else:
                    medicine_name = "Unknown"
                
                return {
                    "name": medicine_name,
                    "confidence": confidence
                }
        except Exception as e:
            print(f"ML prediction error: {e}")
            return None
    
    def _get_medicine_details(self, medicine_name: str) -> Dict:
        """Get medicine details from database"""
        medicine_lower = medicine_name.lower()
        
        # Search in database
        for med_id, med_data in self.medicine_database.items():
            # Robust matching: check ID, brand names, and chemical names
            search_terms = [med_id.lower(), med_data['name'].lower()] + [n.lower() for n in med_data.get('common_names', [])]
            # Handle spelling variations like Paracetemol vs Paracetamol
            if medicine_lower == 'paracetemol':
                medicine_lower = 'paracetamol'
            
            if any(medicine_lower in term for term in search_terms):
                return {
                    "category": med_data.get('category', 'Unknown'),
                    "uses": med_data.get('uses', 'Unknown')
                }
            
            # Substring match for many-at-once trained classes
            if medicine_lower.startswith('af_') or 'aceclo' in medicine_lower or 'acenac' in medicine_lower:
                 if med_id.lower() in medicine_lower:
                    return {
                        "category": med_data.get('category', 'Unknown'),
                        "uses": med_data.get('uses', 'Unknown')
                    }
        
        # Heuristic for medicines that follow naming conventions but aren't in DB
        if '_tablet' in medicine_lower or '_capsule' in medicine_lower:
             return {
                 "category": "General Medication",
                 "uses": "Specific details for this brand not in database. Please consult your doctor."
             }
        
        return {"category": "Unknown", "uses": "Unknown"}
