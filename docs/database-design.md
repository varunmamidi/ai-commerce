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