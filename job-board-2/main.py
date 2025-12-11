from app.core.fastapi import create_app
from app.middleware import AuthMiddleware, RoleAuthorizationMiddleware

# Create FastAPI application instance
app = create_app()

# Add custom authentication middleware
app.add_middleware(AuthMiddleware)

# Add role-based authorization middleware
app.add_middleware(RoleAuthorizationMiddleware)
