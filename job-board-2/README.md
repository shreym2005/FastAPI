
# Project Title -Job Board API


The Job Board API provides endpoints for managing users, jobs, and companies within a job board platform. It enables recruiters and job seekers to interact with job listings, create and manage job postings, and handle user accounts.


## Features

- User registration & login (JWT based)
- Role-based access (Recruiter / Job Seeker)
- Job applications
- Create & manage job listings
- Company management (for recruiters)
- Database migrations with Alembic
- SQLModel ORM for clean, typed models
- Modular service-layer architecture

## Tech Stack
Backend Framework -	FastAPI
ORM / Models - SQLModel (SQLAlchemy)
Database - PostgreSQL
Migrations - Alembic
Authentication - OAuth2 + JWT
Server - Uvicorn

## Project Structure
```
.
├── alembic.ini
├── app
│   ├── __init__.py
│   ├── core
│   │   ├── __init__.py
│   │   ├── database.py
│   │   ├── fastapi.py
│   │   ├── security.py
│   │   └── settings.py
│   ├── main.py
│   ├── middleware
│   │   ├── __init__.py
│   │   ├── authentication.py
│   │   └── authorisation.py
│   ├── models
│   │   ├── __init__.py
│   │   ├── application.py
│   │   ├── base.py
│   │   ├── company.py
│   │   ├── jobs.py
│   │   └── user.py
│   ├── routers
│   │   ├── api.py
│   │   ├── application.py
│   │   ├── auth.py
│   │   ├── company.py
│   │   ├── jobs.py
│   │   └── user.py
│   ├── schemas
│   │   ├── __init__.py
│   │   ├── application.py
│   │   ├── auth.py
│   │   ├── company.py
│   │   ├── jobs.py
│   │   └── user.py
│   ├── services
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   ├── company.py
│   │   ├── jobs.py
│   │   └── user.py
│   └── utils
│       ├── __init__.py
│       ├── dependencies.py
│       └── queries.py
├── migrations
│   ├── README
│   ├── env.py
│   ├── script.py.mako
│   └── versions
│       └── 30ee46efdb46_initial.py
├── postman
│   ├── collections
│   │   └── job-board-api.postman_collection.json
│   ├── environments
│   │   └── New Environment.postman_environment.json
│   └── globals
│       └── workspace.postman_globals.json
├── project.txt
├── pytest.ini
├── requirements.txt
├── tests
    ├── __init__.py
    ├── conftest.py
    ├── test_company.py
    ├── test_jobs.py
    └── test_users.py
```
## Installation

1. Clone the Repository
```
git clone <your-repo-url>
cd job-board-api
```
2. Create & Activate Virtual Environment

```
python3 -m venv venv
source venv/bin/activate
```

3. Install Dependencies

```
pip install -r requirements.txt
```



## Database Setup & Migrations

This project uses PostgreSQL as the database and SQLModel/SQLAlchemy as ORM.
Alembic is used for schema versioning.

### 1. Database Setup

Create Database
```
psql -U postgres
CREATE DATABASE joblistings;
```

Update .env
```
DATABASE_URL=postgresql+psycopg2://<user>:<password>@localhost:5432/joblistings
```
### 2. Alembic Migrations
### Initialize Alembic
```
alembic init migrations
```
Configure Alembic

### In alembic.ini:
```
sqlalchemy.url = postgresql+psycopg2://<user>:<password>@localhost:5432/joblistings
```

### In migrations/env.py:
```
from app.models import SQLModel
target_metadata = SQLModel.metadata
```
### Create a Migration
```
alembic revision --autogenerate -m "Initial migration"
```
### Apply Migrations
alembic upgrade head

Optional: Reset Database
dropdb joblistings
createdb joblistings
alembic upgrade head

## Running the Server
```
uvicorn app.main:app --reload
```

## Environment Variables

To run this project, you will need to add the following environment variables to your .env file

`DATABASE_URL=postgresql+psycopg2://<user>:<password>@localhost:5432/joblistings`

`JWT_SECRET_KEY=your_secret_key`

`JWT_SECRET_KEY=your_secret_key`

`JWT_ALGORITHM=HS256`

`ACCESS_TOKEN_EXPIRE_MINUTES=30`

## API Reference

### Authentication

#### User Login

```http POST /auth/login```

| Parameter  | Type     | Description |
| :--------- | :------- | :---------- |
| `email`    | `string` | Required    |
| `password` | `string` | Required    |

#### User Register

```http POST /users/```

| Parameter   | Type     | Description |
| :---------- | :------- | :---------- |
| `email`     | `string` | Required    |
| `password`  | `string` | Required    |
| `role`      | `string` | Required    |
| `full_name` | `string` | Optional    |

### Jobs

#### Get all jobs

```http GET /jobs```

| Param      | Type     | Description |
| :--------- | :------- | :---------- |
| `location` | `string` | Optional    |
| `limit`    | `int`    | Optional    |
| `offset`   | `int`    | Optional    |

#### Get job by ID

```http GET /jobs/{id}```

| Parameter | Type  | Description |
| :-------- | :---- | :---------- |
| `id`      | `int` | Required    |

#### Create job

```http POST /jobs```

| Field          | Type     | Description |
| :------------- | :------- | :---------- |
| `title`        | `string` | Required    |
| `description`  | `string` | Required    |
| `location`     | `string` | Required    |
| `company_id`   | `int`    | Required    |
| `salary_range` | `string` | Optional    |

### Companies

#### Create company

```http POST /company```

| Field         | Type     | Description |
| :------------ | :------- | :---------- |
| `name`        | `string` | Required    |
| `description` | `string` | Optional    |
| `website`     | `string` | Optional    |

#### Get company by ID

```http GET /company/{id}```

| Parameter | Type  | Description |
| :-------- | :---- | :---------- |
| `id`      | `int` | Required    |

### Applications

#### Apply to job

```http POST /applications```

| Field          | Type     | Description |
| :------------- | :------- | :---------- |
| `job_id`       | `int`    | Required    |
| `resume_url`   | `string` | Required    |
| `cover_letter` | `string` | Optional    |

#### Get applications for a job

```http GET /applications/job/{job_id}```

| Parameter | Type  | Description |
| :-------- | :---- | :---------- |
| `job_id`  | `int` | Required    |

