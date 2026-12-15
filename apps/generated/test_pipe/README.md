# DescribePipeline Pro

> Specialized pipeline tracking, operational records, and visual status metrics

## Product & Domain Summary
- **Product Kind**: Describe Pipeline Management Workspace
- **Archetype**: `generic_crud`
- **Primary Object**: `pipeline`
- **Target Audience**: Specialized practitioners and operations coordinators (Everyday workstation operations and tracking)
- **Navigation Pattern**: `sidebar`
- **Home Page**: `pipeline-dashboard` (`stat_tiles_with_charts`)

## Design Direction (`ledger_precision`)
- **Color Mode**: `light` | **Primary**: `#1E293B` | **Surface**: `#F8FAFC`
- **Typography**: Heading `IBM Plex Sans` · Body `IBM Plex Sans` · Mono `IBM Plex Mono`
- **Shape & Density**: Radius `soft` · Density `comfortable`
- **Rationale**: Clean modern design direction customized for pipeline operations.

## Domain Entities
- **Pipelines** (`pipeline`): `title` (string), `status` (enum), `priority` (enum), `metric_score` (integer)
- **Pipeline Logs** (`pipeline_log`): `note` (string), `logged_on` (date), `pipeline_id` (string)

## Application Screens
- **Pipeline Overview & KPIs** (`/pipeline-dashboard`) — Layout: `stat_tiles_with_charts`
- **Pipeline Table Directory** (`/pipeline-directory`) — Layout: `data_table_with_filters`

## API Endpoints
- `GET /api/pipeline`
- `POST /api/pipeline`
- `PUT /api/pipeline/{item_id}`
- `DELETE /api/pipeline/{item_id}`
- `GET /api/pipeline_log`
- `POST /api/pipeline_log`
- `PUT /api/pipeline_log/{item_id}`
- `DELETE /api/pipeline_log/{item_id}`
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

## SQLAlchemy Models
- `PipelineModel`
- `PipelineLogModel`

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
