from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from database import get_db
from utils.csv_handler import parse_books_csv, parse_members_csv
from utils.audit import log_action

router = APIRouter(prefix="/uploads", tags=["uploads"])


@router.post("/books-csv")
async def upload_books_csv(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """Upload and import books from CSV file"""
    if not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="File must be a CSV file")
    
    try:
        content = await file.read()
        file_content = content.decode("utf-8")
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error reading file: {str(e)}")
    
    # Parse and import
    success_count, error_count, errors = parse_books_csv(file_content, db)
    
    # Log the upload
    log_action(
        db,
        "csv_import",
        "book",
        details=f"Imported {success_count} books, {error_count} errors"
    )
    
    return {
        "status": "completed",
        "success_count": success_count,
        "error_count": error_count,
        "errors": errors if errors else []
    }


@router.post("/members-csv")
async def upload_members_csv(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """Upload and import members from CSV file"""
    if not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="File must be a CSV file")
    
    try:
        content = await file.read()
        file_content = content.decode("utf-8")
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error reading file: {str(e)}")
    
    # Parse and import
    success_count, error_count, errors = parse_members_csv(file_content, db)
    
    # Log the upload
    log_action(
        db,
        "csv_import",
        "member",
        details=f"Imported {success_count} members, {error_count} errors"
    )
    
    return {
        "status": "completed",
        "success_count": success_count,
        "error_count": error_count,
        "errors": errors if errors else []
    }
