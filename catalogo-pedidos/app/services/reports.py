from app.domain.models import PricedRow, ReportRow
from app.repositories.interfaces import DigestRepository, ExportRepository, ReportRepository


class ReportService:
    def __init__(self, reports: ReportRepository):
        self._reports = reports

    def monthly(self, month: str) -> list[ReportRow]:
        return self._reports.monthly(month)


class ExportService:
    def __init__(self, exports: ExportRepository):
        self._exports = exports

    def monthly_rows(self, month: str) -> list[PricedRow]:
        return self._exports.monthly_rows(month)


class DigestService:
    def __init__(self, digest: DigestRepository):
        self._digest = digest

    def daily(self, date: str) -> list[PricedRow]:
        return self._digest.daily(date)
