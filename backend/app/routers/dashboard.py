from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User, AIModel, DriftRecord, BiasReport
from app.schemas import DashboardSummary
from app.utils.security import get_current_user

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])


@router.get("/summary", response_model=DashboardSummary)
def get_dashboard_summary(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    models = db.query(AIModel).filter(AIModel.user_id == current_user.id).all()
    total = len(models)

    # Risk breakdown
    risk_breakdown = {"unacceptable": 0, "high": 0, "limited": 0, "minimal": 0, "not_assessed": 0}
    compliant_count = 0
    for m in models:
        risk_breakdown[m.risk_level] = risk_breakdown.get(m.risk_level, 0) + 1
        if m.status == "compliant":
            compliant_count += 1

    compliance_score = (compliant_count / total * 100) if total > 0 else 0

    # Active alerts (critical drift)
    active_alerts = db.query(DriftRecord).filter(
        DriftRecord.alert_level == "critical",
        DriftRecord.model_id.in_([m.id for m in models])
    ).count() if models else 0

    # Recent activity
    recent = []
    for m in sorted(models, key=lambda x: x.updated_at, reverse=True)[:5]:
        recent.append({
            "type": "model",
            "name": m.name,
            "status": m.status,
            "risk_level": m.risk_level,
            "timestamp": m.updated_at.isoformat(),
        })

    return DashboardSummary(
        total_models=total,
        risk_breakdown=risk_breakdown,
        compliance_score=round(compliance_score, 1),
        active_alerts=active_alerts,
        recent_activity=recent,
    )
