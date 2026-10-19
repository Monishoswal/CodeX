# AuditFlow Sales Engine

> Autonomous deterministic verification for sales pipelines

Built autonomously by Codex.

## Domain Model
- **SaleRecord** (`sale_records`): Recorded sales transaction item

## API Endpoints
- `GET /api/sales`: List sales transactions
- `POST /api/sales`: Create sales transaction

## Workflows
- **Sales Check Pipeline**: Validates and aggregates sales records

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
