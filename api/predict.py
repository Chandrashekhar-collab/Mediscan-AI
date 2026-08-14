import os
import uuid
import shutil
from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from sqlalchemy.orm import Session
from api import deps
from database import models
from database.session import get_db
from backend.core.config import settings
from backend.core.logging import logger
from database.history import PredictionResponse
from typing import List

# Import ML Inference Engine
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from scripts.inference import PneumoniaInference, BrainHemorrhageInference, BrainTumorInference, StrokeInference
from backend.ml.registry import registry, ModelInfo

router = APIRouter()

# Initialize ML Engine(s)
engines = {}
for model_config in registry.get_all_models():
    if model_config.status == "configured":
        try:
            if model_config.id == "pneumonia_v1":
                engines[model_config.modality] = PneumoniaInference(model_config.artifact_path)
            elif model_config.id == "brain_ct_hemorrhage_v1":
                engines[model_config.modality] = BrainHemorrhageInference(model_config.artifact_path)
            elif model_config.id == "brain_mri_tumor_v1":
                engines[model_config.modality] = BrainTumorInference(model_config.artifact_path)
            elif model_config.id == "brain_stroke_v1":
                engines[model_config.modality] = StrokeInference(model_config.artifact_path)
        except Exception as e:
            logger.error(f"Failed to load ML model {model_config.id}: {e}")

@router.get("/models", response_model=List[ModelInfo])
def get_available_models():
    return registry.get_all_models()

@router.post("/", response_model=PredictionResponse)
async def predict_image(
    file: UploadFile = File(...),
    modality: str = Form(...),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(deps.get_current_user)
):
    model_config = registry.get_model(modality)
    if not model_config:
        raise HTTPException(status_code=400, detail=f"Unsupported modality: {modality}")
        
    if model_config.status != "configured":
        raise HTTPException(status_code=503, detail=f"{modality} analysis is not currently available. Please configure a compatible trained model before using this feature.")
        
    ml_engine = engines.get(modality)
    if not ml_engine:
        raise HTTPException(status_code=503, detail=f"ML Engine for {modality} not loaded.")

    # Validate file type via content-type
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File must be an image")

    # Read and validate size (10MB max)
    file_content = await file.read()
    if len(file_content) > 10 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="File too large. Maximum size is 10MB.")

    # Validate image readability securely
    import io
    from PIL import Image
    try:
        img = Image.open(io.BytesIO(file_content))
        img.verify()
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid or corrupted image file")

    # Create upload directory if not exists
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    
    # Save file with unique name securely
    file_extension = os.path.splitext(file.filename)[1].lower()
    if file_extension not in ['.jpg', '.jpeg', '.png']:
        raise HTTPException(status_code=400, detail="Unsupported file extension. Use JPG or PNG.")
        
    unique_filename = f"{uuid.uuid4()}{file_extension}"
    file_path = os.path.join(settings.UPLOAD_DIR, unique_filename)
    
    try:
        with open(file_path, "wb") as buffer:
            buffer.write(file_content)
            
        # Run AI Inference
        result = ml_engine.predict(file_path)
        
        # Save to History
        history_entry = models.History(
            filename=file.filename,
            file_path=file_path,
            prediction=result["prediction"],
            confidence_score=result["confidence_score"],
            owner_id=current_user.id,
            modality=modality,
            model_name=model_config.name,
            model_version=model_config.version,
            status="completed"
        )
        db.add(history_entry)
        db.commit()
        db.refresh(history_entry)
        
        logger.info(f"User {current_user.email} scanned {file.filename} using {modality}: {result['prediction']}")
        
        return {
            "prediction": result["prediction"],
            "confidence_score": result["confidence_score"],
            "filename": file.filename,
            "modality": modality,
            "model_name": model_config.name,
            "model_version": model_config.version
        }
        
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        raise HTTPException(status_code=500, detail="Error processing image")
