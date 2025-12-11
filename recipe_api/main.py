from fastapi import FastAPI
from sqlmodel import SQLModel
from app.config import engine
from app.routers import users, recipes


app = FastAPI()


def create_db_and_tables(engine):
    SQLModel.metadata.create_all(engine)


@app.on_event("startup")
def startup():
    print("starting app...")
    create_db_and_tables(engine)
    print("database and tables created.")


app.include_router(users.router)
app.include_router(recipes.router)
