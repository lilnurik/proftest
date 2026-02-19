# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

University Career Guidance System - FastAPI backend for career orientation testing that uses a Weighted Scoring Model to match students with university faculties based on questionnaire responses (1-5 scale).

**Tech Stack**: FastAPI + MongoDB (Beanie ODM) + Pydantic + JWT Authentication

**Core Algorithm**: `app/services/scoring_service.py` implements weighted scoring:
```
facultyScore = Σ(answer_value × weight)
percentage = (facultyScore / maxPossibleScore) × 100
```

**Authentication**: JWT tokens for admin panel protection. Default credentials in `.env`:
- Username: `administrator`
- Password: `Polito!@#$2024`
- Token lifetime: 24 hours

## Development Commands

### Running the Application
```bash
# Activate virtual environment first
.venv\Scripts\activate  # Windows

# Install dependencies (including JWT libraries)
pip install -r requirements.txt

# Run development server (preferred)
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Alternative
python -m app.main
```

### Database Initialization
```bash
# Initialize MongoDB with seed data (faculties, questions, weights)
python -m scripts.init_db

# WARNING: This clears all existing data before seeding
```

### Testing
```bash
# Install dev dependencies
pip install -r requirements-dev.txt

# Run all tests
pytest

# With coverage
pytest --cov=app tests/

# Run specific test file
pytest tests/test_specific.py
```

### Code Quality
```bash
# Format code
black app/ tests/

# Sort imports
isort app/ tests/

# Linting
flake8 app/ tests/
mypy app/
```

## Architecture

### Directory Structure
```
app/
├── core/          # Configuration, database, and security (JWT)
│   ├── config.py      # Settings including admin credentials
│   ├── database.py    # MongoDB connection
│   └── security.py    # JWT token creation/verification
├── models/        # Beanie Document models (MongoDB collections)
├── schemas/       # Pydantic models for request/response validation
│   └── auth.py        # Authentication schemas
├── crud/          # Database operations (currently minimal, logic in services)
├── services/      # Business logic (scoring_service.py, test_service.py)
├── api/v1/        # FastAPI endpoints
│   └── endpoints/
│       ├── auth.py        # Authentication endpoint
│       ├── test.py        # Public testing endpoints
│       └── admin_*.py     # Admin endpoints (can be protected)
└── admin/         # Admin panel (SQLAdmin - may need migration to MongoDB admin)
```

### Key Models (MongoDB Collections)

**QuestionFacultyWeight** - The most critical model in the system:
- Maps question_id → faculty_id → weight (0.0 to 3.0)
- This is the core of the weighted scoring algorithm
- Each question can have different weights for different faculties
- Example: "I like programming" → IT Faculty: 3.0, Law Faculty: 0.2

**Workflow Models**:
1. TestSession - Created when test starts (stores course, gender, full_name)
2. UserAnswer - Stores answer_value (1-5) for each question
3. TestResult - Stores final scores/percentages for Top-3 faculties

### Service Layer Pattern

Business logic is in `app/services/`, NOT in endpoints:
- `scoring_service.py` - Weighted scoring algorithm (read-only, pure calculation)
- `test_service.py` - Test workflow (start → answer → finish)

Endpoints in `app/api/v1/endpoints/` should be thin wrappers that delegate to services.

### MongoDB with Beanie

Models inherit from `beanie.Document`:
```python
class Faculty(Document):
    name: str
    class Settings:
        name = "faculties"  # Collection name
```

Database connection lifecycle managed in `app/main.py` via `lifespan`:
- Startup: `connect_to_mongo()` initializes Beanie with all document models
- Shutdown: `close_mongo_connection()`

Query pattern:
```python
# Find
await Faculty.find(Faculty.is_active == True).to_list()

# Get by ID
await Faculty.get(PydanticObjectId(faculty_id))

# Insert
await faculty.insert()
```

## Authentication & Security

### JWT Authentication

System uses JWT tokens for admin panel protection:
- **Login endpoint**: `POST /api/v1/auth/login`
- **Token lifetime**: 24 hours (configurable via `ACCESS_TOKEN_EXPIRE_MINUTES`)
- **Algorithm**: HS256

**Implementation files**:
- `app/core/security.py` - Token creation, verification, and user dependency
- `app/api/v1/endpoints/auth.py` - Login endpoint
- `app/schemas/auth.py` - Request/response models

**Protecting endpoints**:
```python
from fastapi import Depends
from app.core.security import get_current_user

@router.get("/protected")
async def protected_endpoint(current_user: str = Depends(get_current_user)):
    # This endpoint requires valid JWT token
    return {"message": f"Authenticated as {current_user}"}
```

**Getting a token**:
```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"username": "administrator", "password": "Polito!@#$2024"}'
```

**Using the token**:
```bash
curl -X GET "http://localhost:8000/api/v1/admin/..." \
  -H "Authorization: Bearer {token}"
```

See `AUTH.md` for detailed authentication documentation.

## Important Patterns

### Weighted Scoring Algorithm

Located in `app/services/scoring_service.py`:

1. Fetch all UserAnswers for the session
2. For each answer, get QuestionFacultyWeights for that question
3. Calculate: `facultyScore += answer_value × weight`
4. Track max possible score: `maxScore += 5 × weight` (5 is max answer)
5. Normalize: `percentage = (facultyScore / maxScore) × 100`
6. Sort by percentage descending, return Top-N

**Critical**: The weights table must be populated for meaningful results. See `scripts/init_db.py` for examples of weight configuration.

### Validation Constraints

Enforced via Pydantic schemas:
- `course` ∈ [1, 2, 3, 4]
- `answer_value` ∈ [1, 2, 3, 4, 5]
- Questions must be active (`is_active=true`)
- Cannot finish test twice (checked in test_service.py)

### API Response Pattern

Standard response includes message + data:
```python
{
    "message": "Success message",
    "data_field": value,
    ...
}
```

## Configuration

Environment variables in `.env` (see `.env.example`):
- `MONGODB_URL` - MongoDB connection string (local or Atlas)
- `MONGODB_DB_NAME` - Database name (default: proftest_db)
- `CORS_ORIGINS` - JSON array of allowed origins (set to `["*"]` for development)
- `SECRET_KEY` - JWT secret key (must be changed in production!)
- `ALGORITHM` - JWT algorithm (default: HS256)
- `ACCESS_TOKEN_EXPIRE_MINUTES` - Token lifetime in minutes (default: 1440 = 24h)
- `ADMIN_USERNAME` - Admin login (default: administrator)
- `ADMIN_PASSWORD` - Admin password (default: Polito!@#$2024)

Settings accessed via `app.core.config.settings` singleton.

**Security Notes**:
- Change `SECRET_KEY` in production (use cryptographically random value)
- Store admin credentials securely (current implementation is for development)
- Consider using environment-specific `.env` files for production

## Testing Workflow

Complete test cycle:
1. POST `/api/v1/test/start` → get session_id
2. GET `/api/v1/questions/` → get active questions
3. POST `/api/v1/test/answer` (repeat for each question)
4. POST `/api/v1/test/finish?session_id=X` → get Top-3 faculties

**Note**: Answers can be updated by re-posting same question_id before finishing test.

## Migration Notes

Project was migrated from PostgreSQL to MongoDB:
- SQLAlchemy → Beanie (ODM)
- Alembic migrations → MongoDB schema-less design
- See `MONGODB_MIGRATION.md` and `README_MONGODB.md` for details
- Admin panel (`app/admin/`) may still reference SQLAdmin - requires attention if using

## Dependencies

**Core dependencies** (in `requirements.txt`):
- `fastapi==0.109.0` - Web framework
- `uvicorn[standard]==0.27.0` - ASGI server
- `pydantic==2.5.3` - Data validation
- `motor==3.3.2` - Async MongoDB driver
- `beanie==1.24.0` - MongoDB ODM
- `python-jose[cryptography]==3.3.0` - JWT token handling
- `passlib[bcrypt]==1.7.4` - Password hashing (for future use)

**Dev dependencies** (in `requirements-dev.txt`):
- `pytest` - Testing framework
- `black` - Code formatting
- `flake8` - Linting
- `mypy` - Type checking
- `isort` - Import sorting

## Common Tasks

### Adding a New Question
1. Insert Question document in MongoDB (via admin panel or script)
2. Create QuestionFacultyWeight entries for each faculty
3. Assign weights (0.0-3.0) based on relevance to each faculty

### Adjusting Weights
Weights determine faculty recommendations. Modify via:
- Direct MongoDB updates
- Admin panel (if functional with MongoDB)
- Re-running `scripts/init_db.py` with new weight values

### Adding a New Faculty
1. Insert Faculty document
2. Create QuestionFacultyWeight entries for ALL existing questions
3. Without weights, new faculty will score 0 for all students

### Protecting an Admin Endpoint
To require authentication for an endpoint:
```python
from fastapi import Depends
from app.core.security import get_current_user

@router.post("/my-admin-endpoint")
async def my_endpoint(
    data: MySchema,
    current_user: str = Depends(get_current_user)  # Add this parameter
):
    # Endpoint now requires valid JWT token
    return {"message": "Success", "admin": current_user}
```

**Note**: Currently admin endpoints are NOT protected by default. Add `Depends(get_current_user)` to protect them.

## API Documentation

Auto-generated at:
- Swagger UI: http://localhost:8000/docs (supports JWT authorization via "Authorize" button)
- ReDoc: http://localhost:8000/redoc
- Root endpoint: http://localhost:8000 (shows service info)
- Custom API docs: `API_ENDPOINTS.md` (detailed endpoint documentation)
- Authentication guide: `AUTH.md` (JWT authentication usage)

**Testing protected endpoints in Swagger UI**:
1. Use `/api/v1/auth/login` to get a token
2. Click "Authorize" button (lock icon) at top of Swagger UI
3. Enter: `Bearer {your_token}`
4. All protected endpoints will now include the token automatically

## Deployment

### Linux Server Deployment

To deploy on Linux server with auto-start on port 9989:

**Quick automated deployment:**
```bash
# Copy files to server
scp -r * user@server-ip:/opt/proftest/

# On server, run deployment script
cd /opt/proftest
chmod +x deploy.sh
./deploy.sh
```

**Manual deployment:**
See `DEPLOYMENT_LINUX.md` for detailed step-by-step instructions.

**Quick reference:**
See `QUICK_DEPLOY.md` for commands cheat sheet.

**Service management after deployment:**
```bash
sudo systemctl status proftest   # Check status
sudo systemctl restart proftest  # Restart service
sudo journalctl -u proftest -f   # View logs
```

Application will be available at `http://server-ip:9989`
