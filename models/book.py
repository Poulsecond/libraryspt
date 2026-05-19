from sqlalchemy import Column, Integer, String, Text, Date

from database.database import Base


class Book(Base):
    __tablename__ = "books"

    id = Column(Integer, primary_key=True, index=True)

    title = Column(String, nullable=False)
    author = Column(String, nullable=False)
    genre = Column(String, nullable=False)
    description = Column(Text, nullable=True)

    pages = Column(Integer, nullable=False)
    year = Column(Integer, nullable=False)

    status = Column(String, default="На полке")

    borrower = Column(String, nullable=True)
    issue_date = Column(Date, nullable=True)
    return_date = Column(Date, nullable=True)

    shelf_code = Column(String, nullable=True)