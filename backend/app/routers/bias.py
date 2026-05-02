from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
import numpy as np
from app.database import get_db
from app.models import User, AIModel, BiasReport
from app.schemas import BiasCheckRequest, BiasReportResponse
from app.utils.security import get_current_user
from app.services.gemini_service import interpret_bias_results

router = APIRouter(prefix="/api/models/{model_id}/bias", tags=["Bias Detection"])


def _compute_bias_metrics(data: dict) -> dict:
    """Compute statistical bias metrics from demo data.
    In production, this would analyze uploaded CSV datasets.
    For the demo, we simulate realistic bias analysis."""

    np.random.seed(42)
    n = 200

    # Simulate predictions for two groups
    group_a_positive_rate = np.random.uniform(0.55, 0.75)
    group_b_positive_rate = np.random.uniform(0.35, 0.60)

    # Statistical Parity Difference (SPD)
    spd = group_a_positive_rate - group_b_positive_rate

    # Disparate Impact Ratio (DIR)
    dir_ratio = group_b_positive_rate / group_a_positive_rate if group_a_positive_rate > 0 else 0

    # Equalized Odds Difference (simulated)
    eod = np.random.uniform(-0.15, 0.15)

    # Overall score
    if abs(spd) < 0.1 and 0.8 <= dir_ratio <= 1.25:
        overall = "pass"
    elif abs(spd) < 0.2 and 0.7 <= dir_ratio <= 1.4:
        overall = "warning"
    else:
        overall = "fail"

    details = {
        "group_a_positive_rate": round(group_a_positive_rate, 4),
        "group_b_positive_rate": round(group_b_positive_rate, 4),
        "sample_size": n,
        "groups_analyzed": data.get("protected_attributes", ["gender"]),
        "analysis_method": "statistical_parity_equalized_odds",
    }

    return {
        "statistical_parity": round(spd, 4),
        "equalized_odds": round(eod, 4),
        "disparate_impact": round(dir_ratio, 4),
        "overall_score": overall,
        "details": details,
    }


@router.post("", response_model=BiasReportResponse, status_code=201)
def run_bias_check(
    model_id: int,
    payload: BiasCheckRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    model = db.query(AIModel).filter(AIModel.id == model_id, AIModel.user_id == current_user.id).first()
    if not model:
        raise HTTPException(status_code=404, detail="Model not found")

    # Compute bias metrics
    metrics = _compute_bias_metrics(payload.model_dump())

    # Get Gemini interpretation
    interpretation = interpret_bias_results(
        statistical_parity=metrics["statistical_parity"],
        equalized_odds=metrics["equalized_odds"],
        disparate_impact=metrics["disparate_impact"],
        protected_attributes=payload.protected_attributes,
        details=metrics["details"],
    )

    report = BiasReport(
        model_id=model.id,
        dataset_name=payload.dataset_name,
        protected_attributes=payload.protected_attributes,
        statistical_parity=metrics["statistical_parity"],
        equalized_odds=metrics["equalized_odds"],
        disparate_impact=metrics["disparate_impact"],
        overall_score=metrics["overall_score"],
        details_json=metrics["details"],
        ai_interpretation=interpretation,
    )
    db.add(report)
    db.commit()
    db.refresh(report)

    return BiasReportResponse.model_validate(report)


@router.get("", response_model=List[BiasReportResponse])
def list_bias_reports(
    model_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    model = db.query(AIModel).filter(AIModel.id == model_id, AIModel.user_id == current_user.id).first()
    if not model:
        raise HTTPException(status_code=404, detail="Model not found")

    reports = db.query(BiasReport).filter(BiasReport.model_id == model_id).order_by(
        BiasReport.created_at.desc()
    ).all()
    return [BiasReportResponse.model_validate(r) for r in reports]
