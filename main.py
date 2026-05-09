from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import engine, Base
from routes import books, members, borrowing, uploads
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create database tables
Base.metadata.create_all(bind=engine)

# Create FastAPI app
app = FastAPI(
    title="LibTrack API",
    description="Smart Library & Book Inventory Management System",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(books.router, prefix="/api/v1")
app.include_router(members.router, prefix="/api/v1")
app.include_router(borrowing.router, prefix="/api/v1")
app.include_router(uploads.router, prefix="/api/v1")


@app.get("/")
def root():
    """Welcome endpoint"""
    return {
        "message": "Welcome to LibTrack API",
        "version": "1.0.0",
        "docs": "/api/docs",
        "health": "/health"
    }


@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "LibTrack API"
    }


@app.get("/api/v1/stats/overview")
def get_overall_stats(db = None):
    """Overall system statistics"""
    from sqlalchemy.orm import Session
    from database import SessionLocal
    from models import Book, Member, BorrowingRecord
    from sqlalchemy import func
    
    db = SessionLocal()
    try:
        total_books = db.query(func.count(Book.id)).scalar()
        total_members = db.query(func.count(Member.id)).scalar()
        total_transactions = db.query(func.count(BorrowingRecord.id)).scalar()
        active_borrows = db.query(func.count(BorrowingRecord.id)).filter(
            BorrowingRecord.status == "active"
        ).scalar()
        
        return {
            "total_books": total_books,
            "total_members": total_members,
            "total_transactions": total_transactions,
            "active_borrows": active_borrows
        }
    finally:
        db.close()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
