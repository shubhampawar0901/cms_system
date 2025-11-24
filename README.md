# CMS Service API

Minimal CMS backend for creator storefronts with versioning support.

## Features

- ✅ **Content Management**: Create/update content with versioning
- ✅ **Publishing Workflow**: Draft → Published → Archived
- ✅ **Version Control**: Rollback to previous versions
- ✅ **API Key Authentication**: Simple and secure
- ✅ **Async Database**: High-performance async MySQL support
- ✅ **Structured Logging**: Comprehensive logging for debugging

## Tech Stack

- **FastAPI**: Modern Python web framework
- **SQLAlchemy**: Async ORM for database operations
- **MySQL**: Database with async driver (aiomysql)
- **Pydantic**: Data validation and settings management
- **Uvicorn**: ASGI server

## Project Structure

```
cms_service/
├── app/
│   ├── database/          # Database connection and base
│   ├── middleware/        # Authentication middleware
│   ├── models/           # SQLAlchemy models
│   ├── routes/           # API endpoints
│   ├── schemas/          # Pydantic schemas
│   ├── services/         # Business logic
│   ├── utils/            # Utilities (logger)
│   ├── config.py         # Configuration management
│   └── main.py           # Application entry point
├── logs/                 # Application logs
├── .env                  # Environment variables (not in git)
├── .env.example          # Environment template
├── requirements.txt      # Python dependencies
└── README.md
```

## Setup

### 1. Clone and Setup Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
# Copy example environment file
cp .env.example .env

# Edit .env with your configuration
# - DATABASE_URL: Your MySQL connection string
# - API_KEYS: Comma-separated API keys for authentication
# - LOG_LEVEL: Logging level (DEBUG, INFO, WARNING, ERROR)
```

### 3. Setup Database

```bash
# Create MySQL database
mysql -u root -p
CREATE DATABASE cms_db;
```

### 4. Run Application

```bash
# Run with uvicorn
python app/main.py

# Or use uvicorn directly
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## API Documentation

Once the application is running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## API Endpoints

### Site Management

- **POST /sites/** - Create a new site (authenticated)
- **GET /sites/{site_id}** - Get site details (public)

### Content Management

- **POST /content/{site_id}** - Create/update content (authenticated)
- **GET /content/{site_id}** - Get published content (public)
- **POST /content/{site_id}/publish** - Publish a draft (authenticated)
- **POST /content/{site_id}/rollback** - Rollback to previous version (authenticated)

### Health Check

- **GET /** - Root health check
- **GET /health** - Detailed health check

## Authentication

All authenticated endpoints require an `X-API-Key` header:

```bash
curl -X POST http://localhost:8000/sites/ \
  -H "X-API-Key: your-secret-api-key" \
  -H "Content-Type: application/json" \
  -d '{"name": "My Store"}'
```

## Example Usage

### 1. Create a Site

```bash
curl -X POST http://localhost:8000/sites/ \
  -H "X-API-Key: your-api-key" \
  -H "Content-Type: application/json" \
  -d '{"name": "My Creator Store"}'
```

### 2. Create Content

```bash
curl -X POST http://localhost:8000/content/1 \
  -H "X-API-Key: your-api-key" \
  -H "Content-Type: application/json" \
  -d '{
    "content": {
      "hero": {
        "title": "Welcome",
        "subtitle": "My amazing store",
        "image_url": "https://example.com/hero.jpg"
      },
      "gallery": {
        "images": [
          {"image_url": "https://example.com/1.jpg", "caption": "Product 1"}
        ]
      },
      "about": {
        "type": "general",
        "description": "About my store"
      }
    }
  }'
```

### 3. Publish Content

```bash
curl -X POST http://localhost:8000/content/1/publish \
  -H "X-API-Key: your-api-key" \
  -H "Content-Type: application/json" \
  -d '{}'
```

### 4. Get Published Content

```bash
curl http://localhost:8000/content/1
```

### 5. Rollback to Previous Version

```bash
curl -X POST http://localhost:8000/content/1/rollback \
  -H "X-API-Key: your-api-key" \
  -H "Content-Type: application/json" \
  -d '{"source_version_number": 1}'
```

## Logging

Logs are written to:
- **Console**: Simple format for development
- **File**: `logs/app.log` with detailed format

Configure logging in `.env`:
```
LOG_LEVEL=INFO
LOG_FILE=logs/app.log
```

## Development

### Code Structure

- **Models**: Database schema (SQLAlchemy)
- **Schemas**: API validation (Pydantic)
- **Services**: Business logic
- **Routes**: API endpoints
- **Middleware**: Authentication

### Best Practices

- All database operations are async
- Comprehensive logging for debugging
- Input validation with Pydantic
- Error handling with proper HTTP status codes
- Clean separation of concerns

## License

MIT

