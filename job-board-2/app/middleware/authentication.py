from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from fastapi.responses import JSONResponse
from app.core import  settings
from app.utils import security

class AuthMiddleware(BaseHTTPMiddleware):
    """
    Middleware that validates JWT tokens for protected routes.
    Skips authentication for paths listed in EXCLUDED_PATHS.
    """

    async def dispatch(self, request: Request, call_next):
        # Skip authentication for public routes
        if request.scope.get("path") in settings.EXCLUDED_PATHS:
            return await call_next(request)

        # Get Authorization header
        auth_header = request.headers.get("Authorization")
        if not auth_header or not auth_header.startswith("Bearer "):
            return JSONResponse(status_code=403, content={"message": "Not authenticated"})

        # Extract JWT token
        token = auth_header.split(" ")[1]

        try:
            # Decode token and store user detail in request state
            payload = security.decode_access_token(token)
            request.state.user = payload.get("sub")

        except Exception:
            return JSONResponse(status_code=401, content={"detail": "Invalid or expired token"})

        return await call_next(request)
