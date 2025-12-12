# Recipe API

A fully functional **FastAPI-based Recipe Management API** featuring authentication, role-based access control, user and recipe management, and database integration using **SQLModel**.

---

##  Features

* User Registration & Authentication (JWT-based)
* Create, Update, Delete, and List Recipes
* Secure Password Hashing

---

##  Project Structure

```
app
├── __init__.py
├── config.py
├── jwt_auth.py
├── models
│   └── models.py
├── password.py
├── routers
│   ├── recipes.py
│   └── users.py
└── schemas
```

---

## Installation & Setup

### 1. Clone the repository

```bash
git clone <your-repository-url>
cd <project-folder>
```

### 2. Create a virtual environment

```bash
python3 -m venv venv
source venv/bin/activate   #for mac
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

---

## Database Setup

This project uses **SQLModel** with SQLite.

### 1. Configure Database URL

Inside `config.py`:

```python
DATABASE_URL = "sqlite:///./test.db"
```

Or set an environment variable:

```bash
export DATABASE_URL="postgresql+asyncpg://user:password@localhost/dbname"
```

### 2. Running Database Migrations (Alembic)

Initialize Alembic:

```bash
alembic init migrations
```

Update `env.py` with SQLModel metadata:

```python
from app.models.models import SQLModel
target_metadata = SQLModel.metadata
```

Generate migration:

```bash
alembic revision --autogenerate -m "Initial migration"
```

Apply migration:

```bash
alembic upgrade head
```

---

##  Running the Application

Use Uvicorn:

```bash
uvicorn app.main:app --reload
```

Server runs at:

```
http://127.0.0.1:8000
```

---

## API Documentation

FastAPI automatically generates documentation:

* Swagger UI: `/docs`
* ReDoc: `/redoc`

---

##  Authentication

Authentication is implemented using **JWT**.

### Login Response Example

```json
{
  "access_token": "<jwt-token>",
  "token_type": "bearer"
}
```

Use in headers:

```
Authorization: Bearer <token>
```

---

##  Testing

Run tests using:

```bash
pytest -s -v
```

---

##  Environment Variables

Create `.env` file:

```
SECRET_KEY=your-secret-key
DATABASE_URL=sqlite:///./app.db
ACCESS_TOKEN_EXPIRE_MINUTES=60
ALGORITHM=HS256
```


