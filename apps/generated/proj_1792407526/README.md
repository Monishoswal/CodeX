# AuditFlow Sales Pipeline

> Deterministic data integrity for financial reporting.

Built autonomously by Codex.

## Domain Model
- **RawTransaction** (`raw_transactions`): 
- **TestFixture** (`test_fixtures`): 
- **ValidationResult** (`validation_results`): 

## API Endpoints
- `POST /v1/ingest`: Ingest raw transaction batch
- `POST /v1/validate/{batch_id}`: Trigger validation pipeline against fixtures

## Workflows
- **Sales Validation Pipeline**: Orchestrates the validation of raw data against versioned fixtures.

## Running the Application

### 1. Instant Browser Preview
Open `standalone_app.html` directly in any web browser.

### 2. Backend (FastAPI + SQLite)
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

### 3. Frontend (React + Vite)
```bash
cd frontend
npm install
npm run dev
```
