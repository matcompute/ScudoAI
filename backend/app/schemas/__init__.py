from pydantic import BaseModel, EmailStr
from typing import Optional, List, Dict, Any
from datetime import datetime


# ─── Auth Schemas ───────────────────────────────────────────────────────────

class UserRegister(BaseModel):
    email: EmailStr
    password: str
    full_name: str
    organization: Optional[str] = ""

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: int
    email: str
    full_name: str
    role: str
    organization: str
    created_at: datetime

    class Config:
        from_attributes = True

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


# ─── AI Model Schemas ──────────────────────────────────────────────────────

class AIModelCreate(BaseModel):
    name: str
    version: Optional[str] = "1.0"
    description: Optional[str] = ""
    model_type: Optional[str] = ""
    framework: Optional[str] = ""
    intended_purpose: Optional[str] = ""
    training_data_description: Optional[str] = ""
    accuracy_score: Optional[float] = None

class AIModelUpdate(BaseModel):
    name: Optional[str] = None
    version: Optional[str] = None
    description: Optional[str] = None
    model_type: Optional[str] = None
    framework: Optional[str] = None
    intended_purpose: Optional[str] = None
    training_data_description: Optional[str] = None
    accuracy_score: Optional[float] = None
    status: Optional[str] = None

class AIModelResponse(BaseModel):
    id: int
    user_id: int
    name: str
    version: str
    description: str
    model_type: str
    framework: str
    intended_purpose: str
    risk_level: str
    status: str
    training_data_description: str
    accuracy_score: Optional[float]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ─── Risk Assessment Schemas ───────────────────────────────────────────────

class RiskAssessmentCreate(BaseModel):
    questionnaire_answers: Dict[str, Any]

class RiskAssessmentResponse(BaseModel):
    id: int
    model_id: int
    assessment_type: str
    risk_level: str
    questionnaire_answers: Dict[str, Any]
    ai_analysis: str
    recommendations: List[str]
    assessed_by: str
    created_at: datetime

    class Config:
        from_attributes = True


# ─── Bias Report Schemas ──────────────────────────────────────────────────

class BiasCheckRequest(BaseModel):
    dataset_name: str
    protected_attributes: List[str]
    target_column: str
    predictions_column: str

class BiasReportResponse(BaseModel):
    id: int
    model_id: int
    dataset_name: str
    protected_attributes: List[str]
    statistical_parity: Optional[float]
    equalized_odds: Optional[float]
    disparate_impact: Optional[float]
    overall_score: str
    details_json: Dict[str, Any]
    ai_interpretation: str
    created_at: datetime

    class Config:
        from_attributes = True


# ─── Explainability Schemas ───────────────────────────────────────────────

class ExplainabilityRequest(BaseModel):
    method: str = "shap"  # shap or lime
    num_features: int = 10

class ExplainabilityResponse(BaseModel):
    id: int
    model_id: int
    method: str
    global_importance: Dict[str, Any]
    local_explanations: List[Dict[str, Any]]
    summary: str
    ai_summary: str
    created_at: datetime

    class Config:
        from_attributes = True


# ─── Drift Schemas ────────────────────────────────────────────────────────

class DriftRecordCreate(BaseModel):
    metric_name: str
    baseline_value: float
    current_value: float

class DriftRecordResponse(BaseModel):
    id: int
    model_id: int
    metric_name: str
    baseline_value: float
    current_value: float
    drift_score: float
    alert_level: str
    recorded_at: datetime

    class Config:
        from_attributes = True


# ─── Compliance Report Schemas ────────────────────────────────────────────

class ComplianceReportResponse(BaseModel):
    id: int
    model_id: int
    report_type: str
    content_markdown: str
    eu_articles_covered: List[str]
    generated_by: str
    created_at: datetime

    class Config:
        from_attributes = True


# ─── Oversight Log Schemas ────────────────────────────────────────────────

class OversightLogCreate(BaseModel):
    action: str
    decision: str
    ai_recommendation: Optional[str] = ""
    human_override: bool = False
    reasoning: Optional[str] = ""

class OversightLogResponse(BaseModel):
    id: int
    model_id: int
    reviewer_id: int
    action: str
    decision: str
    ai_recommendation: str
    human_override: bool
    reasoning: str
    created_at: datetime

    class Config:
        from_attributes = True


# ─── Dashboard Schemas ────────────────────────────────────────────────────

class DashboardSummary(BaseModel):
    total_models: int
    risk_breakdown: Dict[str, int]
    compliance_score: float
    active_alerts: int
    recent_activity: List[Dict[str, Any]]
