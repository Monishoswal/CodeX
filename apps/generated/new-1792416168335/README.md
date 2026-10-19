# HabitFlow

> Master your routines, one day at a time.

Built autonomously by Codex.

## Domain Model
- **User** (`users`): 
- **Habit** (`habits`): 
- **Log** (`logs`): 

## API Endpoints
- `POST /auth/login`: User login
- `POST /habits`: Create habit
- `GET /habits`: List habits
- `POST /logs`: Log completion
- `GET /analytics/summary`: Get monthly stats

## Workflows
- **Streak Calculation Logic**: Calculates current streak based on log history and skip day allowance.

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
