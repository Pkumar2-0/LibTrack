from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from database import get_db
from models import Book, BorrowingRecord
from schemas import BookResponse, BookCreate, BookUpdate
from utils.audit import log_action
from typing import List

router = APIRouter(prefix="/books", tags=["books"])


@router.get("", response_model=List[BookResponse])
def list_books(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    category: str = Query(None),
    title: str = Query(None),
    db: Session = Depends(get_db)
):
    """List all books with pagination and filtering"""
    query = db.query(Book)
    
    if category:
        query = query.filter(Book.category == category)
    if title:
        query = query.filter(Book.title.ilike(f"%{title}%"))
    
    books = query.offset(skip).limit(limit).all()
    return books


@router.get("/{book_id}", response_model=BookResponse)
def get_book(book_id: int, db: Session = Depends(get_db)):
    """Get a specific book by ID"""
    book = db.query(Book).filter(Book.id == book_id).first()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    return book


@router.post("", response_model=BookResponse)
def create_book(book: BookCreate, db: Session = Depends(get_db)):
    """Create a new book"""
    # Check if ISBN already exists
    existing_book = db.query(Book).filter(Book.isbn == book.isbn).first()
    if existing_book:
        raise HTTPException(status_code=400, detail="Book with this ISBN already exists")
    
    new_book = Book(**book.dict())
    new_book.available_copies = new_book.total_copies
    db.add(new_book)
    db.commit()
    db.refresh(new_book)
    
    # Log action
    log_action(db, "create", "book", new_book.id, f"Created book: {new_book.title}")
    
    return new_book


@router.put("/{book_id}", response_model=BookResponse)
def update_book(
    book_id: int,
    book_update: BookUpdate,
    db: Session = Depends(get_db)
):
    """Update a book"""
    book = db.query(Book).filter(Book.id == book_id).first()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    
    update_data = book_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(book, field, value)
    
    db.commit()
    db.refresh(book)
    
    # Log action
    log_action(db, "update", "book", book_id, f"Updated book: {book.title}")
    
    return book


@router.delete("/{book_id}")
def delete_book(book_id: int, db: Session = Depends(get_db)):
    """Delete a book"""
    book = db.query(Book).filter(Book.id == book_id).first()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    
    # Check if book has active borrowing records
    active_records = db.query(BorrowingRecord).filter(
        BorrowingRecord.book_id == book_id,
        BorrowingRecord.status == "active"
    ).first()
    
    if active_records:
        raise HTTPException(
            status_code=400,
            detail="Cannot delete book with active borrowing records"
        )
    
    db.delete(book)
    db.commit()
    
    # Log action
    log_action(db, "delete", "book", book_id, f"Deleted book: {book.title}")
    
    return {"detail": "Book deleted successfully"}


@router.get("/search/by-isbn/{isbn}", response_model=BookResponse)
def search_by_isbn(isbn: str, db: Session = Depends(get_db)):
    """Search book by ISBN"""
    book = db.query(Book).filter(Book.isbn == isbn).first()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    return book


@router.get("/stats/inventory", response_model=dict)
def get_inventory_stats(db: Session = Depends(get_db)):
    """Get library inventory statistics"""
    total_books = db.query(func.count(Book.id)).scalar()
    total_copies = db.query(func.sum(Book.total_copies)).scalar() or 0
    available_copies = db.query(func.sum(Book.available_copies)).scalar() or 0
    borrowed_copies = total_copies - available_copies
    categories = db.query(func.count(func.distinct(Book.category))).scalar()
    
    return {
        "total_books": total_books,
        "total_copies": total_copies,
        "available_copies": available_copies,
        "borrowed_copies": borrowed_copies,
        "categories": categories
    }
