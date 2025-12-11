from httpx import AsyncClient
import pytest
import sys
from pathlib import Path
from sqlmodel import SQLModel
from sqlalchemy.pool import StaticPool
from app.main import app
from app.core import database
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlmodel.ext.asyncio.session import AsyncSession
# Add project root to path so 'app' module can be imported
sys.path.insert(0, str(Path(__file__).parent.parent))

# Create test engine before importing app
# test_engine = create_engine(
#     "sqlite+aiosqlite:///:memory:", 
#     echo=False,
#     poolclass=StaticPool,
#     connect_args={"check_same_thread": False}
# )
async_test_engine = create_async_engine(
    "sqlite+aiosqlite:///:memory:",  
    echo=False,
    poolclass=StaticPool
)
async_session = async_sessionmaker(
    bind=async_test_engine,
    class_=AsyncSession,
    expire_on_commit=False,
)

async def test_get_session():
    async with async_session() as session:
        yield session

app.dependency_overrides[database.get_session] = test_get_session

@pytest.fixture
async def client():
    # Create tables with test engine
    async with async_test_engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.drop_all)
        await conn.run_sync(SQLModel.metadata.create_all)

    
    async with AsyncClient(app=app) as client:
        yield client
    


@pytest.fixture
async def auth_headers_user(client):
    user_payload = {
        "username": "testuser",
        "email": "testuser@gmail.com",
        "password": "testpassword"
    }
    # Register the user
    client.post("/users/", json=user_payload)
    
    # Login to get the token
    login_data = {"email": "testuser@gmail.com", "password": "testpassword"}
    response = client.post("/auth/login", json=login_data)
    token = response.json().get("access_token")

    return {"Authorization": f"Bearer {token}"}

@pytest.fixture
async def auth_headers_recruiter(client):
    recruiter_payload = {
        "username": "testrecruiter",
        "email": "testrecruiter@gmail.com",
        "password": "testpassword",
        "is_recruiter": True
    }
    # Register the recruiter
    client.post("/users/", json=recruiter_payload)
    
    # Login to get the token
    login_data = {"email": "testrecruiter@gmail.com", "password": "testpassword"}
    response = client.post("/auth/login", json=login_data)
    token = response.json().get("access_token")

    return {"Authorization": f"Bearer {token}"}

  
