from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from api import deps
from database import models
from database.session import get_db
from database.history import HistoryResponse, DashboardStats

router = APIRouter()

@router.get("/", response_model=List[HistoryResponse])
def get_user_history(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(deps.get_current_user)
):
    return db.query(models.History).filter(models.History.owner_id == current_user.id).order_by(models.History.created_at.desc()).all()

@router.get("/stats", response_model=DashboardStats)
def get_dashboard_stats(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(deps.get_current_user)
):
    history = db.query(models.History).filter(models.History.owner_id == current_user.id).all()
    
    total_scans = len(history)
    
    modality_stats = {}
    avg_confidence = 0
    if total_scans > 0:
        avg_confidence = sum([h.confidence_score for h in history]) / total_scans
        for h in history:
            mod = h.modality or "Unknown Modality"
            if mod not in modality_stats:
                modality_stats[mod] = {"total": 0, "predictions": {}}
            modality_stats[mod]["total"] += 1
            
            pred = h.prediction or "Unknown"
            if pred not in modality_stats[mod]["predictions"]:
                modality_stats[mod]["predictions"][pred] = 0
            modality_stats[mod]["predictions"][pred] += 1
            
    recent_activity = sorted(history, key=lambda x: x.created_at, reverse=True)[:5]
    
    return {
        "total_scans": total_scans,
        "modality_stats": modality_stats,
        "average_confidence": round(avg_confidence, 2),
        "recent_activity": recent_activity
    }
