from fastapi import APIRouter

from app.api.routes import attachments, auth, dashboard, logs, nonconformities, runs, templates, users

api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(templates.router, prefix="/templates", tags=["templates"])
api_router.include_router(runs.router, prefix="/runs", tags=["runs"])
api_router.include_router(nonconformities.router, prefix="/nonconformities", tags=["nonconformities"])
api_router.include_router(attachments.router, prefix="/attachments", tags=["attachments"])
api_router.include_router(logs.router, prefix="/logs", tags=["logs"])
api_router.include_router(dashboard.router, prefix="/dashboard", tags=["dashboard"])
