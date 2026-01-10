from fastapi import APIRouter
from app.routers import auth, user, company, jobs, application

# Central API router for aggregating all app routes
router = APIRouter()

def include_api_routes():
    """
    Register all application routers into a single unified API router.
    This ensures that all route modules are included at startup.
    """
    router.include_router(auth.router)
    router.include_router(user.router)
    router.include_router(company.router)
    router.include_router(jobs.router)
    router.include_router(application.router)

# Initialize route registration
include_api_routes()
