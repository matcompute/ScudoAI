from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import User, AIModel, ComplianceReport, BiasReport, ExplainabilityReport, DriftRecord, OversightLog
from app.schemas import ComplianceReportResponse
from app.utils.security import get_current_user
from app.services.gemini_service import generate_compliance_report

router = APIRouter(prefix="/api/models/{model_id}/compliance", tags=["Compliance Reports"])


@router.post("", response_model=ComplianceReportResponse, status_code=201)
def create_compliance_report(
    model_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    model = db.query(AIModel).filter(AIModel.id == model_id, AIModel.user_id == current_user.id).first()
    if not model:
        raise HTTPException(status_code=404, detail="Model not found")

    # Gather existing assessment data
    bias = db.query(BiasReport).filter(BiasReport.model_id == model_id).order_by(BiasReport.created_at.desc()).first()
    xai = db.query(ExplainabilityReport).filter(ExplainabilityReport.model_id == model_id).order_by(ExplainabilityReport.created_at.desc()).first()
    drift_count = db.query(DriftRecord).filter(DriftRecord.model_id == model_id, DriftRecord.alert_level == "critical").count()
    oversight_count = db.query(OversightLog).filter(OversightLog.model_id == model_id).count()

    bias_summary = f"Overall score: {bias.overall_score}. SPD: {bias.statistical_parity}, DI: {bias.disparate_impact}" if bias else "No bias assessment performed yet."
    xai_summary = f"Method: {xai.method}. {xai.summary[:200]}" if xai else "No explainability analysis performed yet."
    drift_status = f"{drift_count} critical drift alerts detected." if drift_count else "No drift alerts."
    oversight_summary = f"{oversight_count} human oversight decisions recorded." if oversight_count else "No human oversight records."

    # Generate report via Gemini
    content = generate_compliance_report(
        model_name=model.name,
        intended_purpose=model.intended_purpose,
        model_type=model.model_type,
        risk_level=model.risk_level,
        model_version=model.version,
        prepared_by=current_user.full_name,
        organization=current_user.organization,
        bias_summary=bias_summary,
        xai_summary=xai_summary,
        drift_status=drift_status,
        oversight_summary=oversight_summary,
    )

    report = ComplianceReport(
        model_id=model.id,
        content_markdown=content,
        eu_articles_covered=["Art. 9", "Art. 10", "Art. 11", "Art. 13", "Art. 14", "Art. 15"],
    )
    db.add(report)
    db.commit()
    db.refresh(report)

    return ComplianceReportResponse.model_validate(report)


@router.get("", response_model=List[ComplianceReportResponse])
def list_compliance_reports(
    model_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    model = db.query(AIModel).filter(AIModel.id == model_id, AIModel.user_id == current_user.id).first()
    if not model:
        raise HTTPException(status_code=404, detail="Model not found")

    reports = db.query(ComplianceReport).filter(ComplianceReport.model_id == model_id).order_by(
        ComplianceReport.created_at.desc()
    ).all()
    return [ComplianceReportResponse.model_validate(r) for r in reports]
