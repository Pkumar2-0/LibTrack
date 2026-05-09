from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from database import get_db
from models import BorrowingRecord, Book, Member
from schemas import BorrowingRecordResponse, BorrowingRecordCreate, BorrowingRecordReturn
from utils.audit import log_action
from datetime import datetime, timedelta
from typing import List

router = APIRouter(prefix="/borrowing", tags=["borrowing"])

# Default borrowing period in days
DEFAULT_BORROWING_DAYS = 14


@router.get("", response_model=List[BorrowingRecordResponse])
def list_borrowing_records(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    status: str = Query(None),
    member_id: int = Query(None),
    db: Session = Depends(get_db)
):
    """List all borrowing records"""
    query = db.query(BorrowingRecord)
    
    if status:
        query = query.filter(BorrowingRecord.status == status)
    if member_id:
        query = query.filter(BorrowingRecord.member_id == member_id)
    
    records = query.offset(skip).limit(limit).all()
    return records


@router.get("/{record_id}", response_model=BorrowingRecordResponse)
def get_borrowing_record(record_id: int, db: Session = Depends(get_db)):
    """Get a specific borrowing record"""
    record = db.query(BorrowingRecord).filter(BorrowingRecord.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Borrowing record not found")
    return record


@router.post("", response_model=BorrowingRecordResponse)
def borrow_book(
    borrow_request: BorrowingRecordCreate,
    db: Session = Depends(get_db)
):
    """Create a new borrowing record (borrow a book)"""
    # Check if book exists and is available
    book = db.query(Book).filter(Book.id == borrow_request.book_id).first()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    
    if book.available_copies <= 0:
        raise HTTPException(status_code=400, detail="Book is not available")
    
    # Check if member exists and is active
    member = db.query(Member).filter(Member.id == borrow_request.member_id).first()
    if not member:
        raise HTTPException(status_code=404, detail="Member not found")
    
    if not member.is_active:
        raise HTTPException(status_code=400, detail="Member is not active")
    
    # Check if member has overdue books
    overdue_count = db.query(BorrowingRecord).filter(
        BorrowingRecord.member_id == borrow_request.member_id,
        BorrowingRecord.status == "overdue"
    ).count()
    
    if overdue_count > 0:
        raise HTTPException(status_code=400, detail="Member has overdue books. Please return them first.")
    
    # Create borrowing record
    new_record = BorrowingRecord(
        book_id=borrow_request.book_id,
        member_id=borrow_request.member_id,
        due_date=borrow_request.due_date,
        notes=borrow_request.notes
    )
    
    # Decrease available copies
    book.available_copies -= 1
    
    db.add(new_record)
    db.commit()
    db.refresh(new_record)
    
    # Log action
    log_action(
        db,
        "borrow",
        "borrowing",
        new_record.id,
        f"Member {member.name} borrowed '{book.title}'"
    )
    
    return new_record


@router.post("/{record_id}/return", response_model=dict)
def return_book(
    record_id: int,
    return_request: BorrowingRecordReturn,
    db: Session = Depends(get_db)
):
    """Return a borrowed book"""
    record = db.query(BorrowingRecord).filter(BorrowingRecord.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Borrowing record not found")
    
    if record.status == "returned":
        raise HTTPException(status_code=400, detail="Book already returned")
    
    # Update record
    record.returned_date = datetime.utcnow()
    record.status = "returned"
    record.fine_amount = return_request.fine_amount or 0
    record.notes = return_request.notes
    
    # Increase available copies
    book = db.query(Book).filter(Book.id == record.book_id).first()
    if book:
        book.available_copies += 1
    
    db.commit()
    db.refresh(record)
    
    # Log action
    member = db.query(Member).filter(Member.id == record.member_id).first()
    log_action(
        db,
        "return",
        "borrowing",
        record.id,
        f"Member {member.name if member else 'Unknown'} returned '{book.title if book else 'Unknown'}'"
    )
    
    return {
        "detail": "Book returned successfully",
        "fine_amount": record.fine_amount
    }


@router.get("/member/{member_id}/active", response_model=List[BorrowingRecordResponse])
def get_member_active_borrows(member_id: int, db: Session = Depends(get_db)):
    """Get all active borrowing records for a member"""
    member = db.query(Member).filter(Member.id == member_id).first()
    if not member:
        raise HTTPException(status_code=404, detail="Member not found")
    
    records = db.query(BorrowingRecord).filter(
        BorrowingRecord.member_id == member_id,
        BorrowingRecord.status == "active"
    ).all()
    return records


@router.get("/member/{member_id}/history", response_model=List[BorrowingRecordResponse])
def get_member_borrowing_history(member_id: int, db: Session = Depends(get_db)):
    """Get borrowing history for a member"""
    member = db.query(Member).filter(Member.id == member_id).first()
    if not member:
        raise HTTPException(status_code=404, detail="Member not found")
    
    records = db.query(BorrowingRecord).filter(
        BorrowingRecord.member_id == member_id
    ).order_by(BorrowingRecord.borrowed_date.desc()).all()
    return records


@router.get("/book/{book_id}/borrowing-history", response_model=List[BorrowingRecordResponse])
def get_book_borrowing_history(book_id: int, db: Session = Depends(get_db)):
    """Get borrowing history for a book"""
    book = db.query(Book).filter(Book.id == book_id).first()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    
    records = db.query(BorrowingRecord).filter(
        BorrowingRecord.book_id == book_id
    ).order_by(BorrowingRecord.borrowed_date.desc()).all()
    return records


@router.get("/stats/overdue", response_model=dict)
def get_overdue_stats(db: Session = Depends(get_db)):
    """Get overdue books statistics"""
    now = datetime.utcnow()
    
    overdue_records = db.query(BorrowingRecord).filter(
        BorrowingRecord.status == "active",
        BorrowingRecord.due_date < now
    ).all()
    
    total_overdue = len(overdue_records)
    total_fine = sum(record.fine_amount for record in overdue_records)
    
    return {
        "total_overdue_records": total_overdue,
        "total_fine": total_fine,
        "overdue_records": overdue_records
    }


@router.get("/stats/circulation", response_model=dict)
def get_circulation_stats(db: Session = Depends(get_db)):
    """Get circulation statistics"""
    total_borrows = db.query(func.count(BorrowingRecord.id)).scalar()
    active_borrows = db.query(func.count(BorrowingRecord.id)).filter(
        BorrowingRecord.status == "active"
    ).scalar()
    returned_borrows = db.query(func.count(BorrowingRecord.id)).filter(
        BorrowingRecord.status == "returned"
    ).scalar()
    
    return {
        "total_borrows": total_borrows,
        "active_borrows": active_borrows,
        "returned_borrows": returned_borrows
    }
