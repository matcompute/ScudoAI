from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import User, AIModel, DriftRecord
from app.schemas import DriftRecordCreate, DriftRecordResponse
from app.utils.security import get_current_user

router = APIRouter(prefix="/api/models/{model_id}/drift", tags=["Drift Monitoring"])


@router.post("", response_model=DriftRecordResponse, status_code=201)
def log_drift_record(
    model_id: int,
    payload: DriftRecordCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    model = db.query(AIModel).filter(AIModel.id == model_id, AIModel.user_id == current_user.id).first()
    if not model:
        raise HTTPException(status_code=404, detail="Model not found")

    # Calculate drift score
    if payload.baseline_value != 0:
        drift_score = abs(payload.current_value - payload.baseline_value) / abs(payload.baseline_value)
    else:
        drift_score = abs(payload.current_value - payload.baseline_value)

    # Determine alert level
    if drift_score > 0.2:
        alert_level = "critical"
    elif drift_score > 0.1:
        alert_level = "warning"
    else:
        alert_level = "normal"

    record = DriftRecord(
        model_id=model.id,
        metric_name=payload.metric_name,
        baseline_value=payload.baseline_value,
        current_value=payload.current_value,
        drift_score=round(drift_score, 4),
        alert_level=alert_level,
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    return DriftRecordResponse.model_validate(record)


@router.get("", response_model=List[DriftRecordResponse])
def list_drift_records(
    model_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    model = db.query(AIModel).filter(AIModel.id == model_id, AIModel.user_id == current_user.id).first()
    if not model:
        raise HTTPException(status_code=404, detail="Model not found")

    records = db.query(DriftRecord).filter(DriftRecord.model_id == model_id).order_by(
        DriftRecord.recorded_at.desc()
    ).all()
    return [DriftRecordResponse.model_validate(r) for r in records]
