from datetime import datetime

from fastapi import APIRouter, Request, Form, Depends, HTTPException
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

from sqlalchemy.orm import Session

from database.database import SessionLocal
from models.book import Book

import re


router = APIRouter()

templates = Jinja2Templates(directory="templates")

SHELF_REGEX = r"^[A-Z]{1}[0-9]{1}$"


def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


def parse_date(date_str: str):
    if not date_str:
        return None

    return datetime.strptime(date_str, "%Y-%m-%d").date()


def validate_shelf_code(shelf_code: str):
    if not re.match(SHELF_REGEX, shelf_code):
        raise HTTPException(
            status_code=400,
            detail="Код полки должен быть в формате A1"
        )


@router.get("/")
def home(
    request: Request,
    search: str = "",
    db: Session = Depends(get_db)
):
    query = db.query(Book)

    if search:
        query = query.filter(
            (Book.title.contains(search)) |
            (Book.author.contains(search))
        )

    books = query.order_by(Book.id.desc()).all()

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "books": books,
            "search": search
        }
    )


# =========================
# ДОБАВЛЕНИЕ КНИГИ
# =========================

@router.get("/books/add")
def add_book_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="add_book.html",
        context={}
    )


@router.post("/books/add")
def add_book(
    title: str = Form(...),
    author: str = Form(...),
    genre: str = Form(...),
    description: str = Form(""),
    pages: int = Form(...),
    year: int = Form(...),
    shelf_code: str = Form(...),
    db: Session = Depends(get_db)
):
    validate_shelf_code(shelf_code)

    new_book = Book(
        title=title,
        author=author,
        genre=genre,
        description=description,
        pages=pages,
        year=year,
        status="На полке",
        shelf_code=shelf_code
    )

    db.add(new_book)
    db.commit()

    return RedirectResponse("/", status_code=303)


# =========================
# РЕДАКТИРОВАНИЕ КНИГИ
# =========================

@router.get("/books/edit/{book_id}")
def edit_book_page(
    request: Request,
    book_id: int,
    db: Session = Depends(get_db)
):
    book = db.query(Book).filter(Book.id == book_id).first()

    if not book:
        raise HTTPException(status_code=404)

    return templates.TemplateResponse(
        request=request,
        name="edit_book.html",
        context={
            "book": book
        }
    )


@router.post("/books/edit/{book_id}")
def edit_book(
    book_id: int,
    title: str = Form(...),
    author: str = Form(...),
    genre: str = Form(...),
    description: str = Form(""),
    pages: int = Form(...),
    year: int = Form(...),
    shelf_code: str = Form(...),
    db: Session = Depends(get_db)
):
    book = db.query(Book).filter(Book.id == book_id).first()

    if not book:
        raise HTTPException(status_code=404)

    validate_shelf_code(shelf_code)

    book.title = title
    book.author = author
    book.genre = genre
    book.description = description
    book.pages = pages
    book.year = year

    if book.status == "На полке":
        book.shelf_code = shelf_code

    db.commit()

    return RedirectResponse("/", status_code=303)


# =========================
# ВЫДАЧА КНИГИ
# =========================

@router.get("/books/issue/{book_id}")
def issue_book_page(
    request: Request,
    book_id: int,
    db: Session = Depends(get_db)
):
    book = db.query(Book).filter(Book.id == book_id).first()

    if not book:
        raise HTTPException(status_code=404)

    return templates.TemplateResponse(
        request=request,
        name="issue_book.html",
        context={
            "book": book
        }
    )
@router.post("/books/issue/{book_id}")
def issue_book(
    book_id: int,
    borrower: str = Form(...),
    issue_date: str = Form(...),
    return_date: str = Form(...),
    db: Session = Depends(get_db)
):
    book = db.query(Book).filter(Book.id == book_id).first()

    if not book:
        raise HTTPException(status_code=404)

    if book.status == "Выдана":
        raise HTTPException(
            status_code=400,
            detail="Книга уже выдана"
        )

    book.status = "Выдана"

    book.borrower = borrower
    book.issue_date = parse_date(issue_date)
    book.return_date = parse_date(return_date)

    book.shelf_code = None

    db.commit()

    return RedirectResponse("/", status_code=303)


# =========================
# ВОЗВРАТ КНИГИ
# =========================

@router.get("/books/return/{book_id}")
def return_book_page(
    request: Request,
    book_id: int,
    db: Session = Depends(get_db)
):
    book = db.query(Book).filter(Book.id == book_id).first()

    if not book:
        raise HTTPException(status_code=404)

    return templates.TemplateResponse(
        request=request,
        name="return_book.html",
        context={
            "book": book
        }
    )


@router.post("/books/return/{book_id}")
def return_book(
    book_id: int,
    shelf_code: str = Form(...),
    db: Session = Depends(get_db)
):
    validate_shelf_code(shelf_code)

    book = db.query(Book).filter(Book.id == book_id).first()

    if not book:
        raise HTTPException(status_code=404)

    book.status = "На полке"

    book.borrower = None
    book.issue_date = None
    book.return_date = None

    book.shelf_code = shelf_code

    db.commit()

    return RedirectResponse("/", status_code=303)


# =========================
# УДАЛЕНИЕ
# =========================

@router.get("/books/delete/{book_id}")
def delete_book(
    book_id: int,
    db: Session = Depends(get_db)
):
    book = db.query(Book).filter(Book.id == book_id).first()

    if not book:
        raise HTTPException(status_code=404)

    db.delete(book)
    db.commit()

    return RedirectResponse("/", status_code=303)
########