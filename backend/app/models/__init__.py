from sqlalchemy import Column, Integer, String, DateTime, Float, Text, ForeignKey, JSON, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=False)
    role = Column(String(50), default="analyst")  # admin, analyst, viewer
    organization = Column(String(255), default="")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    ai_models = relationship("AIModel", back_populates="owner")
    oversight_logs = relationship("OversightLog", back_populates="reviewer")


class AIModel(Base):
    __tablename__ = "ai_models"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name = Column(String(255), nullable=False)
    version = Column(String(50), default="1.0")
    description = Column(Text, default="")
    model_type = Column(String(100), default="")  # classification, regression, NLP, CV, etc.
    framework = Column(String(100), default="")  # scikit-learn, PyTorch, TensorFlow, etc.
    intended_purpose = Column(Text, default="")
    risk_level = Column(String(50), default="not_assessed")  # unacceptable, high, limited, minimal, not_assessed
    status = Column(String(50), default="registered")  # registered, assessed, compliant, non_compliant, archived
    training_data_description = Column(Text, default="")
    accuracy_score = Column(Float, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    # Relationships
    owner = relationship("User", back_populates="ai_models")
    risk_assessments = relationship("RiskAssessment", back_populates="ai_model", cascade="all, delete-orphan")
    bias_reports = relationship("BiasReport", back_populates="ai_model", cascade="all, delete-orphan")
    explainability_reports = relationship("ExplainabilityReport", back_populates="ai_model", cascade="all, delete-orphan")
    drift_records = relationship("DriftRecord", back_populates="ai_model", cascade="all, delete-orphan")
    compliance_reports = relationship("ComplianceReport", back_populates="ai_model", cascade="all, delete-orphan")
    oversight_logs = relationship("OversightLog", back_populates="ai_model", cascade="all, delete-orphan")


class RiskAssessment(Base):
    __tablename__ = "risk_assessments"

    id = Column(Integer, primary_key=True, index=True)
    model_id = Column(Integer, ForeignKey("ai_models.id"), nullable=False)
    assessment_type = Column(String(100), default="eu_ai_act")
    risk_level = Column(String(50), nullable=False)
    questionnaire_answers = Column(JSON, default=dict)
    ai_analysis = Column(Text, default="")
    recommendations = Column(JSON, default=list)
    assessed_by = Column(String(255), default="")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    ai_model = relationship("AIModel", back_populates="risk_assessments")


class BiasReport(Base):
    __tablename__ = "bias_reports"

    id = Column(Integer, primary_key=True, index=True)
    model_id = Column(Integer, ForeignKey("ai_models.id"), nullable=False)
    dataset_name = Column(String(255), default="")
    protected_attributes = Column(JSON, default=list)
    statistical_parity = Column(Float, nullable=True)
    equalized_odds = Column(Float, nullable=True)
    disparate_impact = Column(Float, nullable=True)
    overall_score = Column(String(50), default="")  # pass, warning, fail
    details_json = Column(JSON, default=dict)
    ai_interpretation = Column(Text, default="")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    ai_model = relationship("AIModel", back_populates="bias_reports")


class ExplainabilityReport(Base):
    __tablename__ = "explainability_reports"

    id = Column(Integer, primary_key=True, index=True)
    model_id = Column(Integer, ForeignKey("ai_models.id"), nullable=False)
    method = Column(String(50), default="shap")  # shap, lime
    global_importance = Column(JSON, default=dict)
    local_explanations = Column(JSON, default=list)
    summary = Column(Text, default="")
    ai_summary = Column(Text, default="")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    ai_model = relationship("AIModel", back_populates="explainability_reports")


class DriftRecord(Base):
    __tablename__ = "drift_records"

    id = Column(Integer, primary_key=True, index=True)
    model_id = Column(Integer, ForeignKey("ai_models.id"), nullable=False)
    metric_name = Column(String(100), nullable=False)
    baseline_value = Column(Float, nullable=False)
    current_value = Column(Float, nullable=False)
    drift_score = Column(Float, default=0.0)
    alert_level = Column(String(50), default="normal")  # normal, warning, critical
    recorded_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    ai_model = relationship("AIModel", back_populates="drift_records")


class ComplianceReport(Base):
    __tablename__ = "compliance_reports"

    id = Column(Integer, primary_key=True, index=True)
    model_id = Column(Integer, ForeignKey("ai_models.id"), nullable=False)
    report_type = Column(String(100), default="full_annex_iv")
    content_markdown = Column(Text, default="")
    eu_articles_covered = Column(JSON, default=list)
    generated_by = Column(String(50), default="gemini")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    ai_model = relationship("AIModel", back_populates="compliance_reports")


class OversightLog(Base):
    __tablename__ = "oversight_logs"

    id = Column(Integer, primary_key=True, index=True)
    model_id = Column(Integer, ForeignKey("ai_models.id"), nullable=False)
    reviewer_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    action = Column(String(100), nullable=False)  # approve, override, flag, review
    decision = Column(String(100), nullable=False)
    ai_recommendation = Column(Text, default="")
    human_override = Column(Boolean, default=False)
    reasoning = Column(Text, default="")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    ai_model = relationship("AIModel", back_populates="oversight_logs")
    reviewer = relationship("User", back_populates="oversight_logs")
