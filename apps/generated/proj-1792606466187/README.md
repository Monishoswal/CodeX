# HabitPulse

> Master your daily habits, protect your streaks, and achieve consistency.

Built autonomously by Codex.

## Domain Model
- **User** (`users`): User accounts and authentication profiles with role-based permissions.
- **Category** (`categories`): User-defined categories to group habits.
- **Habit** (`habits`): Daily habit definition with target frequency and tracking rules.
- **CheckIn** (`check_ins`): Daily binary Yes/No or Skip completion record per habit.
- **Notification** (`notifications`): In-app notifications and milestone alerts.
- **AuditLog** (`audit_logs`): Immutable log of user actions and system events.

## API Endpoints
- `POST /api/auth/register`: Register a new user account
- `POST /api/auth/login`: Authenticate and get JWT token
- `POST /api/auth/password-reset`: Request password reset email
- `GET /api/habits`: List all habits for current user with filters
- `POST /api/habits`: Create a new habit
- `PUT /api/habits/{habit_id}`: Update an existing habit
- `DELETE /api/habits/{habit_id}`: Archive or delete a habit
- `POST /api/check-ins`: Submit or update daily check-in (Yes/No/Skip)
- `GET /api/check-ins`: Get check-in history with date and category filters
- `GET /api/categories`: List user categories
- `POST /api/categories`: Create a new habit category
- `GET /api/analytics/dashboard`: Get aggregate streak, completion rate, and metrics
- `GET /api/analytics/trends`: Get trend chart data over time
- `GET /api/analytics/monthly`: Get monthly summary breakdown
- `POST /api/habits/import`: Bulk import habits or check-ins via CSV
- `GET /api/habits/export`: Export user habits and check-ins to CSV
- `GET /api/notifications`: Get in-app notifications feed
- `POST /api/notifications/{id}/read`: Mark notification as read
- `GET /api/admin/users`: Admin: List all registered users
- `GET /api/admin/audit-logs`: Admin: View immutable system audit logs

## Workflows
- **Daily Check-in & Streak Calculation**: User submits a Yes/No check-in, system validates uniqueness, updates current streak, and triggers milestone notifications if threshold reached.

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
