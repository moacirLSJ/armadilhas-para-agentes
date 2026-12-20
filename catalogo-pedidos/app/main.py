from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.api import items, orders, reports
from app.container import build_services
from app.domain.errors import DomainError


def create_app(storage: str = "sqlite", db_path: str | None = None) -> FastAPI:
    app = FastAPI(title="Catálogo de pedidos")
    app.state.services = build_services(storage, db_path)
    app.include_router(items.router)
    app.include_router(orders.router)
    app.include_router(reports.router)

    @app.exception_handler(DomainError)
    def handle_domain_error(_: Request, error: DomainError) -> JSONResponse:
        return JSONResponse(
            {"error": {"code": error.code, "message": error.message}}, status_code=error.status
        )

    return app
