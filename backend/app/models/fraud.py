from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List, Dict
from bson import ObjectId
from .transaction import PyObjectId

class FraudAlert(BaseModel):
    id: PyObjectId = Field(default_factory=PyObjectId, alias="_id")
    transaction_id: str = Field(..., description="Related transaction ID")
    user_id: str = Field(..., description="User ID")
    alert_type: str = Field(..., description="Type of fraud alert")
    severity: str = Field(..., description="Alert severity: low, medium, high, critical")
    fraud_score: float = Field(..., description="Fraud probability score")
    fraud_reasons: List[str] = Field(..., description="Reasons for fraud detection")
    status: str = Field(default="pending", description="Alert status: pending, confirmed, dismissed")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    resolved_at: Optional[datetime] = None
    resolved_by: Optional[str] = None
    notes: Optional[str] = None
    
    model_config = {
        "populate_by_name": True,
        "arbitrary_types_allowed": True,
        "json_encoders": {ObjectId: str}
    }

class ModelMetrics(BaseModel):
    id: PyObjectId = Field(default_factory=PyObjectId, alias="_id")
    model_name: str = Field(..., description="ML model name")
    version: str = Field(..., description="Model version")
    accuracy: float = Field(..., description="Model accuracy")
    precision: float = Field(..., description="Model precision")
    recall: float = Field(..., description="Model recall")
    f1_score: float = Field(..., description="F1 score")
    confusion_matrix: Dict = Field(..., description="Confusion matrix")
    training_date: datetime = Field(..., description="Model training date")
    evaluation_date: datetime = Field(default_factory=datetime.utcnow)
    feature_importance: Dict = Field(default={}, description="Feature importance scores")
    
    model_config = {
        "populate_by_name": True,
        "arbitrary_types_allowed": True,
        "json_encoders": {ObjectId: str},
        "protected_namespaces": ()
    }

class DashboardStats(BaseModel):
    total_transactions: int
    fraud_transactions: int
    fraud_rate: float
    total_amount: float
    fraud_amount: float
    alerts_pending: int
    alerts_confirmed: int
    model_accuracy: Optional[float] = None

class FraudTrend(BaseModel):
    date: str
    total_transactions: int
    fraud_transactions: int
    fraud_rate: float