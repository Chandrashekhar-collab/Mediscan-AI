from pydantic import BaseModel
from typing import List, Optional, Dict
from datetime import datetime

class PredictionResponse(BaseModel):
    prediction: str
    confidence_score: float
    filename: str
    modality: str
    model_name: str
    model_version: str

class HistoryResponse(BaseModel):
    id: int
    filename: str
    prediction: str
    confidence_score: float
    created_at: datetime
    modality: str
    model_name: str
    model_version: str
    status: str

    class Config:
        from_attributes = True

class DashboardStats(BaseModel):
    total_scans: int
    modality_stats: Dict[str, dict]
    average_confidence: float
    recent_activity: List[HistoryResponse]
