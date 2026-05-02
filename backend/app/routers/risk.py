from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import User, AIModel, RiskAssessment
from app.schemas import RiskAssessmentCreate, RiskAssessmentResponse
from app.utils.security import get_current_user
from app.services.gemini_service import analyze_risk_assessment

router = APIRouter(prefix="/api/models/{model_id}/risk", tags=["Risk Assessment"])


@router.post("", response_model=RiskAssessmentResponse, status_code=201)
def run_risk_assessment(
    model_id: int,
    payload: RiskAssessmentCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    model = db.query(AIModel).filter(AIModel.id == model_id, AIModel.user_id == current_user.id).first()
    if not model:
        raise HTTPException(status_code=404, detail="Model not found")

    # Call Gemini for risk analysis
    analysis = analyze_risk_assessment(
        model_name=model.name,
        intended_purpose=model.intended_purpose,
        model_type=model.model_type,
        questionnaire_answers=payload.questionnaire_answers,
    )

    assessment = RiskAssessment(
        model_id=model.id,
        risk_level=analysis.get("risk_level", "high"),
        questionnaire_answers=payload.questionnaire_answers,
        ai_analysis=analysis.get("reasoning", ""),
        recommendations=analysis.get("recommendations", []),
        assessed_by=f"Gemini AI + {current_user.full_name}",
    )
    db.add(assessment)

    # Update model risk level
    model.risk_level = assessment.risk_level
    model.status = "assessed"
    db.commit()
    db.refresh(assessment)

    return RiskAssessmentResponse.model_validate(assessment)


@router.get("", response_model=List[RiskAssessmentResponse])
def list_risk_assessments(
    model_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    model = db.query(AIModel).filter(AIModel.id == model_id, AIModel.user_id == current_user.id).first()
    if not model:
        raise HTTPException(status_code=404, detail="Model not found")

    assessments = db.query(RiskAssessment).filter(RiskAssessment.model_id == model_id).order_by(
        RiskAssessment.created_at.desc()
    ).all()
    return [RiskAssessmentResponse.model_validate(a) for a in assessments]
