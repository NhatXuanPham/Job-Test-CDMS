# Change Data Management Service Project at kSynerX

The goal of this assignment is to develop a prototype of a simple Change Data Management Service (CDMS) for storing only changes of data, including:
- emulating a real inventory service (with limited features).
- developing a change data service with different update mechanisms.
- implementing exactly once change with possible failure handles.
- performing tests under spike loads

## Tech stack
- Python 3.11+
- FastAPI, Uvicorn
- PostgreSQL
- SQLAlchemy 2.0, Alembic, Psycopg 3

## Setup
### 1. Install Dependencies
```bash
pip install -r requirements.txt
```
### 2. Configure Environment Variables
Copy `.env.example` to `.env` and update `DATABASE_URL` with your PostgreSQL credentials:
```bash
cp .env.example .env
```
### 3. Run Database Migrations
```bash
alembic upgrade head
```
### 4. Start the Service
```bash
uvicorn main:app --reload
```
- Health Check: `GET http://localhost:8000/health`
- API Documentation: `http://localhost:8000/docs`