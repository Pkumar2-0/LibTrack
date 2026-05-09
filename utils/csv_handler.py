import pandas as pd
from io import StringIO
from models import Book, Member
from sqlalchemy.orm import Session
from typing import Tuple, Dict, List


def parse_books_csv(file_content: str, db: Session) -> Tuple[int, int, List[str]]:
    """
    Parse and import books from CSV file
    Expected columns: isbn, title, author, publisher, publication_year, category, total_copies, description
    
    Returns: (success_count, error_count, errors_list)
    """
    success_count = 0
    error_count = 0
    errors = []

    try:
        df = pd.read_csv(StringIO(file_content))
        
        # Validate required columns
        required_columns = ["isbn", "title", "author"]
        missing_columns = [col for col in required_columns if col not in df.columns]
        if missing_columns:
            return 0, len(df), [f"Missing required columns: {', '.join(missing_columns)}"]

        for idx, row in df.iterrows():
            try:
                # Check if book already exists
                existing_book = db.query(Book).filter(Book.isbn == row["isbn"]).first()
                if existing_book:
                    error_count += 1
                    errors.append(f"Row {idx + 2}: ISBN {row['isbn']} already exists")
                    continue

                book = Book(
                    isbn=str(row["isbn"]).strip(),
                    title=str(row["title"]).strip(),
                    author=str(row["author"]).strip(),
                    publisher=str(row.get("publisher", "")).strip() if pd.notna(row.get("publisher")) else None,
                    publication_year=int(row["publication_year"]) if pd.notna(row.get("publication_year")) else None,
                    category=str(row.get("category", "")).strip() if pd.notna(row.get("category")) else None,
                    total_copies=int(row.get("total_copies", 1)) if pd.notna(row.get("total_copies")) else 1,
                    description=str(row.get("description", "")).strip() if pd.notna(row.get("description")) else None,
                )
                book.available_copies = book.total_copies
                db.add(book)
                success_count += 1
            except Exception as e:
                error_count += 1
                errors.append(f"Row {idx + 2}: {str(e)}")
                continue

        db.commit()
    except Exception as e:
        return 0, len(df) if 'df' in locals() else 1, [str(e)]

    return success_count, error_count, errors


def parse_members_csv(file_content: str, db: Session) -> Tuple[int, int, List[str]]:
    """
    Parse and import members from CSV file
    Expected columns: member_id, name, email, phone, address, membership_type
    
    Returns: (success_count, error_count, errors_list)
    """
    success_count = 0
    error_count = 0
    errors = []

    try:
        df = pd.read_csv(StringIO(file_content))
        
        # Validate required columns
        required_columns = ["member_id", "name"]
        missing_columns = [col for col in required_columns if col not in df.columns]
        if missing_columns:
            return 0, len(df), [f"Missing required columns: {', '.join(missing_columns)}"]

        for idx, row in df.iterrows():
            try:
                # Check if member already exists
                existing_member = db.query(Member).filter(Member.member_id == row["member_id"]).first()
                if existing_member:
                    error_count += 1
                    errors.append(f"Row {idx + 2}: Member ID {row['member_id']} already exists")
                    continue

                member = Member(
                    member_id=str(row["member_id"]).strip(),
                    name=str(row["name"]).strip(),
                    email=str(row.get("email", "")).strip() if pd.notna(row.get("email")) else None,
                    phone=str(row.get("phone", "")).strip() if pd.notna(row.get("phone")) else None,
                    address=str(row.get("address", "")).strip() if pd.notna(row.get("address")) else None,
                    membership_type=str(row.get("membership_type", "student")).strip() if pd.notna(row.get("membership_type")) else "student",
                )
                db.add(member)
                success_count += 1
            except Exception as e:
                error_count += 1
                errors.append(f"Row {idx + 2}: {str(e)}")
                continue

        db.commit()
    except Exception as e:
        return 0, len(df) if 'df' in locals() else 1, [str(e)]

    return success_count, error_count, errors
