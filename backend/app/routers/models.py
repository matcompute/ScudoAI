from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import User, AIModel
from app.schemas import AIModelCreate, AIModelUpdate, AIModelResponse
from app.utils.security import get_current_user

router = APIRouter(prefix="/api/models", tags=["AI Models"])


@router.post("", response_model=AIModelResponse, status_code=201)
def create_model(
    payload: AIModelCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    model = AIModel(user_id=current_user.id, **payload.model_dump())
    db.add(model)
    db.commit()
    db.refresh(model)
    return AIModelResponse.model_validate(model)


@router.get("", response_model=List[AIModelResponse])
def list_models(
    risk_level: str = None,
    status: str = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(AIModel).filter(AIModel.user_id == current_user.id)
    if risk_level:
        query = query.filter(AIModel.risk_level == risk_level)
    if status:
        query = query.filter(AIModel.status == status)
    return [AIModelResponse.model_validate(m) for m in query.order_by(AIModel.updated_at.desc()).all()]


@router.get("/{model_id}", response_model=AIModelResponse)
def get_model(
    model_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    model = db.query(AIModel).filter(AIModel.id == model_id, AIModel.user_id == current_user.id).first()
    if not model:
        raise HTTPException(status_code=404, detail="Model not found")
    return AIModelResponse.model_validate(model)


@router.put("/{model_id}", response_model=AIModelResponse)
def update_model(
    model_id: int,
    payload: AIModelUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    model = db.query(AIModel).filter(AIModel.id == model_id, AIModel.user_id == current_user.id).first()
    if not model:
        raise HTTPException(status_code=404, detail="Model not found")

    update_data = payload.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(model, key, value)
    db.commit()
    db.refresh(model)
    return AIModelResponse.model_validate(model)


@router.delete("/{model_id}", status_code=204)
def delete_model(
    model_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    model = db.query(AIModel).filter(AIModel.id == model_id, AIModel.user_id == current_user.id).first()
    if not model:
        raise HTTPException(status_code=404, detail="Model not found")
    db.delete(model)
    db.commit()
