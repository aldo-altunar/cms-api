from fastapi import APIRouter, Depends, status

from app.activity.api.dependencies import get_get_metrics, get_record_activity
from app.activity.api.schemas import ActivityCreate, ActivityResponse, metrics_to_json
from app.activity.application.use_cases import GetMetrics, RecordActivity

router = APIRouter(prefix="/api", tags=["Activity & Metrics"])


@router.post("/activity", response_model=ActivityResponse, status_code=status.HTTP_201_CREATED)
def log_activity(payload: ActivityCreate, use_case: RecordActivity = Depends(get_record_activity)):
    return ActivityResponse.from_entity(use_case.execute(payload.to_entity()))


@router.get("/metrics")
def get_metrics(use_case: GetMetrics = Depends(get_get_metrics)):
    return metrics_to_json(use_case.execute())
