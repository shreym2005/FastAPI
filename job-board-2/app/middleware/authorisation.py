from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse
from app.core import settings
from app.utils import security


class RoleAuthorizationMiddleware(BaseHTTPMiddleware):

    async def dispatch(self, request: Request, call_next):

        method = request.method
        path = request.scope.get("path")
        #path = request.url.path.rstrip("/") or "/"
        path=path.rstrip("/") or "/"
        
        if path in [p.rstrip("/") for p in settings.EXCLUDED_PATHS]:
            return await call_next(request)

        # Try exact match first
        allowed_roles = settings.PERMISSIONS.get((method, path))

        # If no exact match
        if allowed_roles is None:
            for (m, base_path), roles in settings.PERMISSIONS.items():
                if m == method and path.startswith(base_path):
                    allowed_roles = roles
                    break

        if allowed_roles is None:
            return JSONResponse(
                {"detail": f"Permission rule not defined for route {method} {path}"},
                status_code=403,
            )

        # Check Authorization header
        auth_header = request.headers.get("Authorization")
        if not auth_header:
            return JSONResponse(
                {"detail": "Missing Authorization header"}, status_code=401
            )

        # Decode JWT
        try:
            token = auth_header.replace("Bearer ", "")
            payload = security.decode_access_token(token)
            user_role = payload.get("role")
            print("Role:",user_role)
        except Exception:
            
            return JSONResponse(
                {"detail": "Invalid or expired token"}, status_code=401
            )

        # Role validation
        if user_role not in allowed_roles:
            return JSONResponse(
                {"detail": "You are not allowed to access this endpoint"},
                status_code=403,
            )

        request.state.user = payload
        return await call_next(request)
