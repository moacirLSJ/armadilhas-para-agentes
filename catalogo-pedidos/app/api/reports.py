from fastapi import APIRouter

from app.api.deps import Month, ServicesDep
from app.domain.models import ReportRow

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("/monthly")
def monthly_report(month: Month, services: ServicesDep) -> list[ReportRow]:
    return services.reports.monthly(month)
