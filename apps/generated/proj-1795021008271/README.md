# Jewellery Shop Develop Software Solution Automation & Verification Pipeline

> Dedicated piece management, live operational records, and visual status metrics

## Product & Domain Summary
- **Product Kind**: Fine Jewellery Piece Workspace
- **Archetype**: `inventory_stock`
- **Primary Object**: `piece`
- **Target Audience**: Specialized practitioners and operations leads (Everyday workstation operations, monitoring, and tracking)
- **Navigation Pattern**: `sidebar`
- **Home Page**: `piece-dashboard` (`stat_tiles_with_charts`)

## Design Direction (`editorial_calm`)
- **Color Mode**: `light` | **Primary**: `#D4AF37` | **Surface**: `#FBF9F5`
- **Typography**: Heading `Fraunces` · Body `Source Sans 3` · Mono `JetBrains Mono`
- **Shape & Density**: Radius `round` · Density `comfortable`
- **Rationale**: Domain-authentic editorial_calm direction calibrated for piece operations.

## Domain Entities
- **Pieces** (`piece`): `title` (string), `status` (enum), `priority` (enum), `metric_value` (currency)
- **Piece Logs** (`piece_log`): `note` (string), `logged_on` (date), `piece_id` (string)

## Application Screens
- **Piece Overview & KPIs** (`/piece-dashboard`) — Layout: `stat_tiles_with_charts`
- **Piece Directory Table** (`/piece-directory`) — Layout: `data_table_with_filters`

## API Endpoints
- `GET /api/piece`
- `POST /api/piece`
- `PUT /api/piece/{item_id}`
- `DELETE /api/piece/{item_id}`
- `GET /api/piece_log`
- `POST /api/piece_log`
- `PUT /api/piece_log/{item_id}`
- `DELETE /api/piece_log/{item_id}`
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
- `PieceModel`
- `PieceLogModel`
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
