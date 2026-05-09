# LibTrack API Platform

A comprehensive backend system for managing Smart Library & Book Inventory operations. Built with FastAPI and SQLite, providing RESTful APIs for mobile/web integration.

## Features

- **📚 Book Management**: Add, update, search, and manage book inventory
- **👥 Member Management**: Manage student/faculty/staff members
- **📤 Borrowing Operations**: Track book borrowing and return records
- **📊 Analytics**: Library inventory and circulation statistics
- **📁 CSV Imports**: Bulk upload books and members via CSV
- **📝 Audit Logs**: Complete audit trail of all system operations
- **🔍 Search & Filter**: Advanced search by ISBN, category, member ID, etc.

## Project Structure

```
SmartLib/
├── main.py                 # FastAPI application entry point
├── database.py            # Database configuration
├── models.py              # SQLAlchemy ORM models
├── schemas.py             # Pydantic validation schemas
├── requirements.txt       # Python dependencies
├── libtrack.db           # SQLite database (auto-created)
├── routes/               # API route handlers
│   ├── books.py         # Books endpoints
│   ├── members.py       # Members endpoints
│   ├── borrowing.py     # Borrowing operations endpoints
│   └── uploads.py       # CSV upload endpoints
└── utils/               # Utility functions
    ├── csv_handler.py   # CSV parsing and import logic
    └── audit.py         # Audit logging utilities
```

## Installation

1. **Clone/Setup the project**
   ```bash
   cd SmartLib
   ```

2. **Create a Python virtual environment** (recommended)
   ```bash
   python -m venv venv
   source venv/bin/activate    # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

## Running the API

Start the development server:
```bash
python main.py
```

Or using uvicorn directly:
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at: `http://localhost:8000`

- **Interactive API Docs**: `http://localhost:8000/api/docs`
- **Alternative Docs**: `http://localhost:8000/api/redoc`

## API Endpoints Overview

### Books
- `GET /api/v1/books` - List all books with pagination
- `GET /api/v1/books/{book_id}` - Get book details
- `POST /api/v1/books` - Create new book
- `PUT /api/v1/books/{book_id}` - Update book
- `DELETE /api/v1/books/{book_id}` - Delete book
- `GET /api/v1/books/search/by-isbn/{isbn}` - Search by ISBN
- `GET /api/v1/books/stats/inventory` - Inventory statistics

### Members
- `GET /api/v1/members` - List all members
- `GET /api/v1/members/{member_id}` - Get member details
- `POST /api/v1/members` - Create new member
- `PUT /api/v1/members/{member_id}` - Update member
- `DELETE /api/v1/members/{member_id}` - Deactivate member
- `GET /api/v1/members/search/by-id/{member_id}` - Search by member ID
- `GET /api/v1/members/search/by-email/{email}` - Search by email
- `GET /api/v1/members/stats/overview` - Member statistics

### Borrowing Operations
- `GET /api/v1/borrowing` - List all borrowing records
- `POST /api/v1/borrowing` - Borrow a book
- `POST /api/v1/borrowing/{record_id}/return` - Return a book
- `GET /api/v1/borrowing/member/{member_id}/active` - Active borrows for member
- `GET /api/v1/borrowing/member/{member_id}/history` - Borrowing history
- `GET /api/v1/borrowing/book/{book_id}/borrowing-history` - Book borrowing history
- `GET /api/v1/borrowing/stats/overdue` - Overdue statistics
- `GET /api/v1/borrowing/stats/circulation` - Circulation statistics

### CSV Uploads
- `POST /api/v1/uploads/books-csv` - Import books from CSV
- `POST /api/v1/uploads/members-csv` - Import members from CSV

### System
- `GET /` - Welcome endpoint
- `GET /health` - Health check
- `GET /api/v1/stats/overview` - Overall system statistics

## Usage Examples

### Create a Book
```bash
curl -X POST "http://localhost:8000/api/v1/books" \
  -H "Content-Type: application/json" \
  -d '{
    "isbn": "978-0-13-110362-7",
    "title": "The C Programming Language",
    "author": "Kernighan, Dennis M.",
    "publisher": "Prentice Hall",
    "publication_year": 1988,
    "category": "Programming",
    "total_copies": 3,
    "description": "Classic programming book"
  }'
```

### Create a Member
```bash
curl -X POST "http://localhost:8000/api/v1/members" \
  -H "Content-Type: application/json" \
  -d '{
    "member_id": "STU001",
    "name": "John Doe",
    "email": "john@example.com",
    "phone": "+1234567890",
    "membership_type": "student"
  }'
```

### Borrow a Book
```bash
curl -X POST "http://localhost:8000/api/v1/borrowing" \
  -H "Content-Type: application/json" \
  -d '{
    "book_id": 1,
    "member_id": 1,
    "due_date": "2026-06-09T00:00:00"
  }'
```

### Return a Book
```bash
curl -X POST "http://localhost:8000/api/v1/borrowing/1/return" \
  -H "Content-Type: application/json" \
  -d '{
    "fine_amount": 0,
    "notes": "Book returned in good condition"
  }'
```

### Upload Books CSV
```bash
curl -X POST "http://localhost:8000/api/v1/uploads/books-csv" \
  -F "file=@books.csv"
```

## CSV Import Format

### Books CSV
```csv
isbn,title,author,publisher,publication_year,category,total_copies,description
978-0-13-110362-7,The C Programming Language,Kernighan,Prentice Hall,1988,Programming,3,Classic
978-0-201-63361-0,Design Patterns,Gang of Four,Addison-Wesley,1994,Programming,2,Essential
```

### Members CSV
```csv
member_id,name,email,phone,address,membership_type
STU001,John Doe,john@example.com,+1234567890,123 Main St,student
FAC001,Dr. Jane Smith,jane@example.com,+0987654321,456 Oak Ave,faculty
```

## Database Schema

### Books Table
- `id`: Primary key
- `isbn`: Unique ISBN identifier
- `title`: Book title
- `author`: Author name
- `publisher`: Publisher name
- `publication_year`: Year of publication
- `category`: Book category
- `total_copies`: Total copies in library
- `available_copies`: Currently available copies
- `status`: Book status (available, borrowed, damaged, lost)
- `description`: Book description

### Members Table
- `id`: Primary key
- `member_id`: Unique member identifier
- `email`: Email address
- `name`: Full name
- `phone`: Phone number
- `address`: Address
- `membership_type`: Type (student, faculty, staff)
- `is_active`: Active status

### Borrowing Records Table
- `id`: Primary key
- `book_id`: Reference to book
- `member_id`: Reference to member
- `borrowed_date`: Date borrowed
- `due_date`: Due date
- `returned_date`: Date returned (if applicable)
- `status`: Status (active, returned, overdue)
- `fine_amount`: Fine amount if overdue

### Audit Logs Table
- `id`: Primary key
- `action`: Action performed (create, update, delete, borrow, return)
- `entity_type`: Type of entity (book, member, borrowing)
- `entity_id`: ID of affected entity
- `details`: Additional details
- `timestamp`: Timestamp of action

## Environment Variables

Optional configuration via `.env` file:
```
DATABASE_URL=sqlite:///./libtrack.db
```

## Future Enhancements

- Authentication & Authorization (JWT)
- Advanced Analytics & Reporting
- Email notifications for due dates
- Fine calculation automation
- Reading analytics
- Mobile app integration
- Data export (PDF, Excel)

## Testing

Run tests with pytest:
```bash
pytest
```

## Troubleshooting

### Port already in use
```bash
uvicorn main:app --port 8001
```

### Database locked error
Delete `libtrack.db` to reset:
```bash
rm libtrack.db
```

## License

This project is provided as-is for educational purposes.

## Support

For issues or questions, please refer to the interactive API documentation at `/api/docs`.
