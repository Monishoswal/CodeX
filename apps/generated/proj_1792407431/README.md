# AuditFlow Sales Engine

> Precision-engineered financial data integrity and automated reporting.

Built autonomously by Codex.

## Domain Model
- **SalesRecord** (`sales_records`): 
- **ValidationFixture** (`validation_fixtures`): 
- **AuditLog** (`audit_logs`): 

## API Endpoints
- `POST /v1/ingest`: Ingest raw sales data stream
- `POST /v1/pipeline/run`: Trigger validation and aggregation pipeline
- `GET /v1/reports/{month}`: Retrieve aggregated monthly report

## Workflows
- **Monthly Closing Pipeline**: End-to-end processing of sales data for a specific month.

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
