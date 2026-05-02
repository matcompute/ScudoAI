from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import User, AIModel, OversightLog
from app.schemas import OversightLogCreate, OversightLogResponse
from app.utils.security import get_current_user

router = APIRouter(prefix="/api/models/{model_id}/oversight", tags=["Human Oversight"])


@router.post("", response_model=OversightLogResponse, status_code=201)
def log_oversight_decision(
    model_id: int,
    payload: OversightLogCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    model = db.query(AIModel).filter(AIModel.id == model_id, AIModel.user_id == current_user.id).first()
    if not model:
        raise HTTPException(status_code=404, detail="Model not found")

    log = OversightLog(
        model_id=model.id,
        reviewer_id=current_user.id,
        action=payload.action,
        decision=payload.decision,
        ai_recommendation=payload.ai_recommendation or "",
        human_override=payload.human_override,
        reasoning=payload.reasoning or "",
    )
    db.add(log)
    db.commit()
    db.refresh(log)

    return OversightLogResponse.model_validate(log)


@router.get("", response_model=List[OversightLogResponse])
def list_oversight_logs(
    model_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    model = db.query(AIModel).filter(AIModel.id == model_id, AIModel.user_id == current_user.id).first()
    if not model:
        raise HTTPException(status_code=404, detail="Model not found")

    logs = db.query(OversightLog).filter(OversightLog.model_id == model_id).order_by(
        OversightLog.created_at.desc()
    ).all()
    return [OversightLogResponse.model_validate(l) for l in logs]
