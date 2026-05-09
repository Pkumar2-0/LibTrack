from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime


# Book Schemas
class BookBase(BaseModel):
    isbn: str
    title: str
    author: str
    publisher: Optional[str] = None
    publication_year: Optional[int] = None
    category: Optional[str] = None
    total_copies: int = 1
    description: Optional[str] = None


class BookCreate(BookBase):
    pass


class BookUpdate(BaseModel):
    title: Optional[str] = None
    author: Optional[str] = None
    publisher: Optional[str] = None
    publication_year: Optional[int] = None
    category: Optional[str] = None
    total_copies: Optional[int] = None
    available_copies: Optional[int] = None
    description: Optional[str] = None


class BookResponse(BookBase):
    id: int
    available_copies: int
    status: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Member Schemas
class MemberBase(BaseModel):
    member_id: str
    name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    membership_type: str = "student"


class MemberCreate(MemberBase):
    pass


class MemberUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    membership_type: Optional[str] = None
    is_active: Optional[bool] = None


class MemberResponse(MemberBase):
    id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Borrowing Record Schemas
class BorrowingRecordBase(BaseModel):
    book_id: int
    member_id: int
    due_date: datetime
    notes: Optional[str] = None


class BorrowingRecordCreate(BorrowingRecordBase):
    pass


class BorrowingRecordReturn(BaseModel):
    borrowing_id: int
    fine_amount: Optional[int] = 0
    notes: Optional[str] = None


class BorrowingRecordResponse(BorrowingRecordBase):
    id: int
    borrowed_date: datetime
    returned_date: Optional[datetime] = None
    status: str
    fine_amount: int

    class Config:
        from_attributes = True


# Statistics and Analytics Schemas
class BookInventoryStats(BaseModel):
    total_books: int
    total_copies: int
    available_copies: int
    borrowed_copies: int
    categories: int


class MemberStats(BaseModel):
    total_members: int
    active_members: int
    total_borrowed: int
    overdue_records: int
