# VM Manager API

A modern, production-ready REST API for virtual machine management built with FastAPI, PostgreSQL, and following Senior Backend Developer best practices.

## 🚀 Features

- **Complete CRUD Operations** - Create, read, update, and delete virtual machines
- **State Management** - Start, stop, and monitor VM status
- **Data Validation** - Comprehensive input validation using Pydantic
- **Database Integration** - Async PostgreSQL with SQLAlchemy 2.0
- **Database Migrations** - Alembic for schema versioning
- **Error Handling** - Centralized error handling with custom exceptions
- **Logging** - Structured logging with correlation IDs
- **Testing** - Comprehensive test suite with pytest
- **API Documentation** - Automatic OpenAPI/Swagger documentation
- **Docker Support** - Complete containerization setup
- **Type Safety** - Full type hints throughout the codebase
- **Senior-Level Architecture** - Clean architecture with separation of concerns

## 📋 Table of Contents

- [Architecture](#architecture)
- [Quick Start](#quick-start)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
- [API Endpoints](#api-endpoints)
- [Testing](#testing)
- [Database Management](#database-management)
- [Docker Deployment](#docker-deployment)
- [Development](#development)
- [Best Practices Implemented](#best-practices-implemented)
- [Project Structure](#project-structure)
- [Contributing](#contributing)

## 🏗️ Architecture

This project follows Clean Architecture principles and implements several design patterns:

### Technology Stack

- **Framework:** FastAPI 0.104+ (High-performance async web framework)
- **Database:** PostgreSQL with asyncpg driver
- **ORM:** SQLAlchemy 2.0 with async support
- **Migrations:** Alembic
- **Validation:** Pydantic v2
- **Testing:** pytest with async support
- **Logging:** Loguru with structured logging
- **Containerization:** Docker & Docker Compose
- **Documentation:** Automatic OpenAPI/Swagger

### Architecture Layers

```
┌─────────────────────────────────────┐
│           API Layer (FastAPI)        │
├─────────────────────────────────────┤
│         Service Layer (Logic)       │
├─────────────────────────────────────┤
│       Repository Layer (ORM)        │
├─────────────────────────────────────┤
│        Database (PostgreSQL)        │
└─────────────────────────────────────┘
```

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- PostgreSQL 15+
- Docker & Docker Compose (for containerized setup)

### 1. Clone and Setup

```bash
# Clone the repository
git clone <your-repo-url>
cd vm-manager-api

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt
```

### 2. Environment Configuration

```bash
# Copy environment file
cp .env.example .env

# Edit .env with your database credentials
nano .env
```

### 3. Database Setup

```bash
# Create database
createdb vm_manager
createdb vm_manager_test

# Run migrations
alembic upgrade head
```

### 4. Run the Application

```bash
# Development mode
python run.py

# Or using uvicorn directly
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at:
- **API Base URL:** http://localhost:8000
- **Interactive Docs:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

## ⚙️ Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection string | `postgresql+asyncpg://postgres:password@localhost:5432/vm_manager` |
| `TEST_DATABASE_URL` | Test database connection string | `postgresql+asyncpg://postgres:password@localhost:5432/vm_manager_test` |
| `DEBUG` | Enable debug mode | `False` |
| `SECRET_KEY` | Secret key for JWT | `dev-secret-key` |
| `API_V1_STR` | API v1 prefix | `/api/v1` |
| `HOST` | Server host | `0.0.0.0` |
| `PORT` | Server port | `8000` |
| `LOG_LEVEL` | Logging level | `INFO` |

### VM Configuration Limits

| Resource | Minimum | Maximum |
|----------|---------|---------|
| CPU Cores | 1 | 32 |
| RAM (MB) | 512 | 65,536 (64GB) |
| Disk (GB) | 10 | 2,048 (2TB) |

## 📖 Usage

### Creating a Virtual Machine

```bash
curl -X POST "http://localhost:8000/api/v1/vms/" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "web-server-01",
    "cpu_cores": 4,
    "ram_mb": 8192,
    "disk_gb": 100
  }'
```

### Starting a VM

```bash
curl -X POST "http://localhost:8000/api/v1/vms/1/start"
```

### Listing All VMs

```bash
curl "http://localhost:8000/api/v1/vms/?skip=0&limit=10"
```

### Getting VM Status

```bash
curl "http://localhost:8000/api/v1/vms/1/status"
```

## 🛠️ API Endpoints

### Virtual Machine Management

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/v1/vms/` | Create a new VM |
| `GET` | `/api/v1/vms/` | List all VMs (paginated) |
| `GET` | `/api/v1/vms/{id}` | Get VM details |
| `PUT` | `/api/v1/vms/{id}` | Update VM configuration |
| `DELETE` | `/api/v1/vms/{id}` | Delete VM (must be stopped) |

### VM State Management

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/v1/vms/{id}/start` | Start a stopped VM |
| `POST` | `/api/v1/vms/{id}/stop` | Stop a running VM |
| `GET` | `/api/v1/vms/{id}/status` | Get VM status |

### Health Checks

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Root endpoint |
| `GET` | `/health` | Health check |

### VM States

- **stopped** - VM is stopped and can be started or deleted
- **running** - VM is running and can be stopped
- **error** - VM is in error state and requires intervention

## 🧪 Testing

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test categories
pytest -m unit
pytest -m integration

# Run tests with verbose output
pytest -v

# Run specific test file
pytest tests/test_vms.py
```

### Test Categories

- **Unit Tests** - Test individual components in isolation
- **Integration Tests** - Test API endpoints with database
- **Performance Tests** - Load testing and benchmarks

### Test Coverage

The project maintains >80% test coverage across all modules:

- API endpoints testing
- Service layer testing
- Database operations testing
- Error handling testing
- Edge case testing

## 🗄️ Database Management

### Migrations

```bash
# Create a new migration
alembic revision --autogenerate -m "Add new feature"

# Apply migrations
alembic upgrade head

# Rollback migrations
alembic downgrade -1

# View migration history
alembic history
```

### Database Schema

The main VM table includes:

```sql
CREATE TABLE vms (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) UNIQUE NOT NULL,
    cpu_cores INTEGER NOT NULL CHECK (cpu_cores >= 1 AND cpu_cores <= 32),
    ram_mb INTEGER NOT NULL CHECK (ram_mb >= 512 AND ram_mb <= 65536),
    disk_gb INTEGER NOT NULL CHECK (disk_gb >= 10 AND disk_gb <= 2048),
    status VARCHAR(20) NOT NULL DEFAULT 'stopped' CHECK (status IN ('running', 'stopped', 'error')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

## 🐳 Docker Deployment

### Using Docker Compose (Recommended)

```bash
# Start all services
docker-compose -f docker/docker-compose.yml up -d

# View logs
docker-compose -f docker/docker-compose.yml logs -f api

# Stop services
docker-compose -f docker/docker-compose.yml down
```

### Services Included

- **API Server** - FastAPI application
- **PostgreSQL** - Primary database
- **PostgreSQL Test** - Test database
- **Redis** - Caching (for future features)
- **nginx** - Reverse proxy

### Manual Docker Build

```bash
# Build image
docker build -f docker/Dockerfile -t vm-manager-api .

# Run container
docker run -p 8000:8000 --env-file .env vm-manager-api
```

## 👨‍💻 Development

### Development Setup

```bash
# Install development dependencies
pip install -r requirements-dev.txt

# Install pre-commit hooks
pre-commit install

# Run code formatting
black app/ tests/
isort app/ tests/

# Run linting
flake8 app/ tests/
mypy app/
```

### Code Quality Tools

- **Black** - Code formatting
- **isort** - Import sorting
- **flake8** - Linting
- **mypy** - Type checking
- **pre-commit** - Git hooks

### Adding New Features

1. Create feature branch: `git checkout -b feature/new-feature`
2. Write tests first (TDD approach)
3. Implement feature following existing patterns
4. Update documentation
5. Run full test suite
6. Submit pull request

## ✨ Best Practices Implemented

### Code Architecture

- **Clean Architecture** - Separation of concerns with distinct layers
- **Dependency Injection** - Loose coupling between components
- **Repository Pattern** - Abstract data access layer
- **Service Layer** - Business logic separation
- **Factory Pattern** - Object creation abstraction

### FastAPI Best Practices

- **Async/Await** - Full async implementation
- **Pydantic V2** - Modern data validation
- **Dependency Injection** - Proper DI container usage
- **Exception Handling** - Centralized error management
- **Request/Response Models** - Strict API contracts
- **API Versioning** - Future-proof API design

### Database Best Practices

- **Async SQLAlchemy** - Non-blocking database operations
- **Database Constraints** - Data integrity at DB level
- **Migration Scripts** - Version-controlled schema changes
- **Connection Pooling** - Efficient resource management
- **Query Optimization** - Indexed and optimized queries

### Security Best Practices

- **Input Validation** - Comprehensive data validation
- **SQL Injection Prevention** - Parameterized queries
- **Error Message Sanitization** - No sensitive data exposure
- **CORS Configuration** - Proper cross-origin setup
- **Health Checks** - Application monitoring

### Testing Best Practices

- **Test Isolation** - Independent test execution
- **Factory Pattern** - Reusable test data creation
- **Async Testing** - Proper async test handling
- **Coverage Requirements** - Minimum 80% coverage
- **Test Categories** - Unit, integration, and e2e tests

### Logging Best Practices

- **Structured Logging** - JSON formatted logs
- **Correlation IDs** - Request tracing
- **Log Levels** - Appropriate logging levels
- **Performance Monitoring** - Request timing logs
- **Error Tracking** - Comprehensive error logging

### DevOps Best Practices

- **Docker Multi-stage** - Optimized container builds
- **Health Checks** - Container health monitoring
- **Environment Configuration** - 12-factor app principles
- **Secrets Management** - Secure credential handling
- **CI/CD Ready** - Automated testing and deployment

## 📁 Project Structure

```
vm-manager-api/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI application
│   ├── config.py              # Configuration management
│   ├── database.py            # Database setup
│   ├── exceptions.py          # Custom exceptions
│   ├── api/
│   │   ├── v1/
│   │   │   ├── router.py      # API v1 router
│   │   │   └── endpoints/
│   │   │       └── vms.py     # VM endpoints
│   ├── core/
│   │   ├── logging.py         # Logging configuration
│   │   └── security.py        # Security utilities
│   ├── middleware/
│   │   ├── error_handler.py   # Error handling middleware
│   │   └── logging_middleware.py # Request logging
│   ├── models/
│   │   └── vm.py              # SQLAlchemy models
│   ├── schemas/
│   │   └── vm.py              # Pydantic schemas
│   └── services/
│       └── vm_service.py      # Business logic
├── tests/
│   ├── conftest.py            # Test configuration
│   ├── test_vms.py           # API endpoint tests
│   ├── test_vm_service.py    # Service layer tests
│   └── fixtures/
│       └── vm_fixtures.py    # Test fixtures
├── alembic/                   # Database migrations
│   ├── env.py
│   ├── script.py.mako
│   └── versions/
├── docker/
│   ├── Dockerfile
│   └── docker-compose.yml
├── requirements.txt           # Production dependencies
├── requirements-dev.txt       # Development dependencies
├── alembic.ini               # Alembic configuration
├── pytest.ini               # Pytest configuration
├── .env.example              # Environment template
├── .gitignore
├── run.py                    # Application runner
└── README.md
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Make your changes following the established patterns
4. Add tests for new functionality
5. Ensure all tests pass: `pytest`
6. Run code quality checks: `black`, `isort`, `flake8`, `mypy`
7. Commit your changes: `git commit -m 'Add amazing feature'`
8. Push to the branch: `git push origin feature/amazing-feature`
9. Open a Pull Request

### Code Standards

- Follow PEP 8 style guidelines
- Use type hints throughout
- Write comprehensive docstrings
- Maintain test coverage above 80%
- Follow existing architectural patterns

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:

1. Check the [API Documentation](http://localhost:8000/docs)
2. Review the test cases for usage examples
3. Check existing issues in the repository
4. Create a new issue with detailed information

## 🔄 Changelog

### v1.0.0
- Initial release with complete VM management functionality
- Full CRUD operations for virtual machines
- State management (start/stop/status)
- Comprehensive test suite
- Docker containerization
- Production-ready architecture

---

**Built with ❤️ using FastAPI and modern Python best practices for Senior Backend Developers**
