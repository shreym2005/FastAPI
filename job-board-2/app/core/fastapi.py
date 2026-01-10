from fastapi import FastAPI
from app.routers.api import router
from fastapi.middleware.cors import CORSMiddleware
from app.core import database


def create_app() -> FastAPI:
    """
    Creates and configures the FastAPI application.
    Sets up database initialization, registers routers,
    and enables CORS middleware.
    """
    app = FastAPI()

    @app.on_event("startup")
    async def on_startup():
        """
        Runs when the application starts.
        Ensures all database tables are created before serving requests.
        """
        await database.create_db_and_tables()

    # Include all API routes from the central router
    app.include_router(router)

    # Enable CORS for allowing external clients to access the API
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    return app
