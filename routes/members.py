from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from database import get_db
from models import Member, BorrowingRecord
from schemas import MemberResponse, MemberCreate, MemberUpdate
from utils.audit import log_action
from typing import List

router = APIRouter(prefix="/members", tags=["members"])


@router.get("", response_model=List[MemberResponse])
def list_members(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    is_active: bool = Query(None),
    db: Session = Depends(get_db)
):
    """List all members with pagination"""
    query = db.query(Member)
    
    if is_active is not None:
        query = query.filter(Member.is_active == is_active)
    
    members = query.offset(skip).limit(limit).all()
    return members


@router.get("/{member_id}", response_model=MemberResponse)
def get_member(member_id: int, db: Session = Depends(get_db)):
    """Get a specific member by ID"""
    member = db.query(Member).filter(Member.id == member_id).first()
    if not member:
        raise HTTPException(status_code=404, detail="Member not found")
    return member


@router.post("", response_model=MemberResponse)
def create_member(member: MemberCreate, db: Session = Depends(get_db)):
    """Create a new member"""
    # Check if member_id already exists
    existing_member = db.query(Member).filter(Member.member_id == member.member_id).first()
    if existing_member:
        raise HTTPException(status_code=400, detail="Member with this ID already exists")
    
    new_member = Member(**member.dict())
    db.add(new_member)
    db.commit()
    db.refresh(new_member)
    
    # Log action
    log_action(db, "create", "member", new_member.id, f"Created member: {new_member.name}")
    
    return new_member


@router.put("/{member_id}", response_model=MemberResponse)
def update_member(
    member_id: int,
    member_update: MemberUpdate,
    db: Session = Depends(get_db)
):
    """Update a member"""
    member = db.query(Member).filter(Member.id == member_id).first()
    if not member:
        raise HTTPException(status_code=404, detail="Member not found")
    
    update_data = member_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(member, field, value)
    
    db.commit()
    db.refresh(member)
    
    # Log action
    log_action(db, "update", "member", member_id, f"Updated member: {member.name}")
    
    return member


@router.delete("/{member_id}")
def delete_member(member_id: int, db: Session = Depends(get_db)):
    """Delete a member (deactivate instead)"""
    member = db.query(Member).filter(Member.id == member_id).first()
    if not member:
        raise HTTPException(status_code=404, detail="Member not found")
    
    # Check if member has active borrowing records
    active_records = db.query(BorrowingRecord).filter(
        BorrowingRecord.member_id == member_id,
        BorrowingRecord.status == "active"
    ).first()
    
    if active_records:
        raise HTTPException(
            status_code=400,
            detail="Cannot delete member with active borrowing records. Please return all books first."
        )
    
    # Deactivate instead of deleting
    member.is_active = False
    db.commit()
    
    # Log action
    log_action(db, "deactivate", "member", member_id, f"Deactivated member: {member.name}")
    
    return {"detail": "Member deactivated successfully"}


@router.get("/search/by-id/{member_id}", response_model=MemberResponse)
def search_by_member_id(member_id: str, db: Session = Depends(get_db)):
    """Search member by member_id"""
    member = db.query(Member).filter(Member.member_id == member_id).first()
    if not member:
        raise HTTPException(status_code=404, detail="Member not found")
    return member


@router.get("/search/by-email/{email}", response_model=MemberResponse)
def search_by_email(email: str, db: Session = Depends(get_db)):
    """Search member by email"""
    member = db.query(Member).filter(Member.email == email).first()
    if not member:
        raise HTTPException(status_code=404, detail="Member not found")
    return member


@router.get("/stats/overview", response_model=dict)
def get_member_stats(db: Session = Depends(get_db)):
    """Get member statistics"""
    total_members = db.query(func.count(Member.id)).scalar()
    active_members = db.query(func.count(Member.id)).filter(Member.is_active == True).scalar()
    total_borrowed = db.query(func.count(BorrowingRecord.id)).filter(
        BorrowingRecord.status == "active"
    ).scalar()
    overdue_records = db.query(func.count(BorrowingRecord.id)).filter(
        BorrowingRecord.status == "overdue"
    ).scalar()
    
    return {
        "total_members": total_members,
        "active_members": active_members,
        "total_borrowed": total_borrowed,
        "overdue_records": overdue_records
    }
