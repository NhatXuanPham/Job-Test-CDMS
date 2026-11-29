# Change Data Management Service Project at kSynerX

The goal of this assignment is to develop a prototype of a simple Change Data Management Service (CDMS) for storing only changes of data, including:
- emulating a real inventory service (with limited features).
- developing a change data service with different update mechanisms.
- implementing exactly once change with possible failure handles.
- performing tests under spike loads

## Tech stack
- Python 3.12
- FastAPI, Uvicorn
- PostgreSQL
- SQLAlchemy 2.0, Alembic, Psycopg 3
- APScheduler, httpx, openpyxl, Faker

## Database
There are 2 tables in PostgreSQL (schema file in `db/schema.sql`):
- `products`: current product data and `currentHash`
- `productChanges`: change history with `contentHash`, `source`, and `changes`

Before saving, product data is hashed with SHA-256 to check if it already exists or changed.

## Setup
### 1. Run with Docker
Copy `.env.example` to `.env`, then run:
```bash
docker compose up --build -d
```
- CDMS: `http://localhost:8000/docs`
- Vietful Emulator: `http://localhost:8001/docs`

### 2. Run locally
Install packages:
```bash
pip install -r requirements.txt
```
Copy `.env.example` to `.env` and update your PostgreSQL info, then run migration:
```bash
alembic upgrade head
```
Run emulator and CDMS:
```bash
uvicorn emulator.main:app --port 8001
uvicorn main:app --port 8000
```

## API
- `GET /health`
- `POST /api/products/webhook`
- `POST /api/products/excel`

## Test
Run client scripts:
```bash
python -m clients.webhook_client
python -m clients.excel_client
```
Run tests:
```bash
python -m tests.dedup_test
python -m tests.spike_test 100 10
```