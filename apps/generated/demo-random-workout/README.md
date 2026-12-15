# Habit Tracker & Streak Consistency Engine

> Dedicated fitness management, live operational records, and visual status metrics

## Product & Domain Summary
- **Product Kind**: Personal Fitness Workspace
- **Archetype**: `community_feed`
- **Primary Object**: `fitness`
- **Target Audience**: Specialized practitioners and operations leads (Everyday workstation operations, monitoring, and tracking)
- **Navigation Pattern**: `sidebar`
- **Home Page**: `fitness-dashboard` (`stat_tiles_with_charts`)

## Design Direction (`playful_momentum`)
- **Color Mode**: `light` | **Primary**: `#C2381E` | **Surface**: `#FFFDF9`
- **Typography**: Heading `Plus Jakarta Sans` · Body `Plus Jakarta Sans` · Mono `Fira Code`
- **Shape & Density**: Radius `round` · Density `comfortable`
- **Rationale**: Domain-authentic playful_momentum direction calibrated for fitness operations.

## Domain Entities
- **Fitnesss** (`fitness`): `title` (string), `status` (enum), `priority` (enum), `metric_value` (integer)
- **Fitness Logs** (`fitness_log`): `note` (string), `logged_on` (date), `fitness_id` (string)

## Application Screens
- **Fitness Overview & KPIs** (`/fitness-dashboard`) — Layout: `stat_tiles_with_charts`
- **Fitness Directory Table** (`/fitness-directory`) — Layout: `data_table_with_filters`

## API Endpoints
- `GET /api/fitness`
- `POST /api/fitness`
- `PUT /api/fitness/{item_id}`
- `DELETE /api/fitness/{item_id}`
- `GET /api/fitness_log`
- `POST /api/fitness_log`
- `PUT /api/fitness_log/{item_id}`
- `DELETE /api/fitness_log/{item_id}`
- `POST /api/auth/register`
- `POST /api/auth/login`
- `POST /api/auth/logout`
- `GET /api/auth/me`
- `POST /api/auth/reset-password`
- `GET /api/auth/status`
- `GET /api/privacy/export`
- `DELETE /api/privacy/account`
- `GET /api/security/threat-model`
- `GET /api/analytics/summary`
- `POST /api/seed`
- `GET /api/health`
- `POST /api/automations/run`

## SQLAlchemy Models
- `FitnessModel`
- `FitnessLogModel`
- `AutomationExecutionModel`

## Local Execution

### 1. Instant Standalone UI
Open `standalone_app.html` directly in any browser (zero external CDN dependencies).

### 2. Backend API (`FastAPI` + `SQLite`)
```bash
cd backend
pip install -r requirements.txt
python seed.py
uvicorn main:app --reload --port 8000
```

### 3. React + Vite Frontend
```bash
cd frontend
npm install
npm run dev
```
