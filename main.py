from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from database.database import Base, engine
from routers.books import router as books_router

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Библиотечная система")

app.mount("/static", StaticFiles(directory="static"), name="static")

templates = Jinja2Templates(directory="templates")

app.include_router(books_router)