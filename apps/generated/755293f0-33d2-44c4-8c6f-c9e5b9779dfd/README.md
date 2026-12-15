# HabitForge

> Establish daily routines, maintain consistency, and visualize long-term progress.

Built autonomously by Codex.

## Domain Model
- **User** (`users`): Registered platform user accounts with authentication and role.
- **Category** (`categories`): Groups related habits into structured categories.
- **Habit** (`habits`): Core habit record representing a daily routine being tracked.
- **CompletionLog** (`completion_logs`): Daily record of habit status (done, skipped, frozen).
- **Notification** (`notifications`): In-app notifications and alerts feed.
- **ActivityFeed** (`activity_feeds`): Chronological log of user actions and habit updates.
- **AuditLog** (`audit_logs`): Immutable administrative audit log of system events.
- **ChangeHistory** (`change_histories`): Tracks past revisions and modifications to records.

## API Endpoints
- `POST /api/auth/register`: Register new user account
- `POST /api/auth/login`: Sign in with email and password
- `POST /api/auth/password-reset-request`: Request self-serve password reset email
- `GET /api/habits`: List and filter user habits with search and multi-column sort
- `POST /api/habits`: Create a new habit with field validation and duplicate check
- `PUT /api/habits/{id}`: Update habit details and record change history
- `DELETE /api/habits/{id}`: Remove a habit record
- `POST /api/habits/{id}/checkin`: Record daily completion status (done, skipped, frozen) with duplicate check-in prevention
- `GET /api/categories`: List habit categories
- `POST /api/categories`: Create a new habit category
- `GET /api/dashboard/metrics`: Fetch dashboard metrics, completion counters, and streak overviews
- `GET /api/analytics/trends`: Fetch trend charts data and calendar heatmaps
- `GET /api/analytics/monthly-summary`: Fetch aggregated monthly summary consistency breakdown
- `POST /api/habits/import-csv`: Upload and seed habits from CSV spreadsheet
- `GET /api/habits/export-csv`: Download filtered habit datasets as CSV
- `GET /api/notifications`: Fetch in-app notification feed
- `GET /api/activity-feed`: Fetch chronological activity feed of updates
- `GET /api/admin/users`: Admin panel: list and manage registered users
- `GET /api/admin/audit-logs`: Admin panel: inspect immutable audit logs

## Workflows
- **Daily Habit Check-in & Streak Engine**: Records daily completion, checks for duplicate check-ins, updates streaks, and allocates freeze tokens if missed.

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
