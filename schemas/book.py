from typing import Optional
from pydantic import BaseModel, field_validator
import re


SHELF_REGEX = r"^[A-Z]{1}[0-9]{1}$"


class BookBase(BaseModel):
    title: str
    author: str
    genre: str
    description: Optional[str] = None

    pages: int
    year: int

    borrower: Optional[str] = None
    issue_date: Optional[str] = None
    return_date: Optional[str] = None

    shelf_code: Optional[str] = None

    @field_validator("shelf_code")
    @classmethod
    def validate_shelf_code(cls, value):
        if value is None or value == "":
            return value

        if not re.match(SHELF_REGEX, value):
            raise ValueError(
                "Код полки должен быть в формате: A1, B7, Z0"
            )

        return value


class BookCreate(BookBase):
    pass


class BookUpdate(BookBase):
    pass