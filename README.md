# AI-Commerce

AI-Enhanced e-Commerce Platform built using Python,
FastAPI, PostgreSQL, HTML, CSS and JavaScript.

## Project Phases

- Phase 1: Fullstack e-Commerce Application
- Phase 2: Generative AI and Agentic AI Integration

## Current Features

- FastAPI application setup
- Layered project structure
- Environment-based configuration
- API versioning
- Health check endpoint
- Swagger documentation
- Automated API tests

## Backend Setup

1. Navigate to the backend directory.
2. Create and activate a Python virtual environment.
3. Install dependencies using requirements.txt.
4. Copy .env.example to .env.
5. Start the FastAPI application.

## Run Application

python -m uvicorn app.main:app --reload

## API Documentation

http://localhost:8000/docs

## Run Tests

python -m pytest -v


# Database Design

## Database

PostgreSQL

## Database Name

ai_commerce_db

## ORM

SQLAlchemy 2.x

## Database Driver

Psycopg 3

## Migration Tool

Alembic

## Database Design Principles

- Relational database design
- Normalization
- Primary and foreign keys
- Database constraints
- Transaction management
- Connection pooling
- Secure configuration

## Implemented Tables

- categories
- alembic_version (managed by Alembic)

## Planned Tables

- users
- addresses
- products
- product_images
- carts
- cart_items
- orders
- order_items
- payments
- reviews
- inventory_transactions
- order_status_history
- customer_preferences

## Connection Pool

- Pool size: 5
- Maximum overflow: 10
- Pool timeout: 30 seconds

## Apply Database Migrations

alembic upgrade head

## Generate Migration

alembic revision --autogenerate -m "description"

## Database Readiness Endpoint

GET /api/v1/health/ready