# Sales CRM

> Opportunity pipeline stages, revenue forecasting, and deal conversion

## Product & Domain Summary
- **Product Kind**: B2B Sales Pipeline & Deal Revenue Tracking
- **Archetype**: `crm_pipeline`
- **Primary Object**: `sales_deal`
- **Target Audience**: Account executives, sales directors, and revenue ops leads (Daily sales pipeline reviews and revenue forecasting)
- **Navigation Pattern**: `sidebar`
- **Home Page**: `pipeline-kanban` (`kanban_board`)

## Design Direction (`kanban_focus`)
- **Color Mode**: `light` | **Primary**: `#047857` | **Surface**: `#F3F4F6`
- **Typography**: Heading `DM Sans` · Body `Inter` · Mono `JetBrains Mono`
- **Shape & Density**: Radius `round` · Density `compact`
- **Rationale**: Executive enterprise CRM aesthetic with deep emerald pipeline accents, high information density, and clear contrast for high-stakes deal tracking.

## Domain Entities
- **Sales Deals** (`sales_deal`): `deal_name` (string), `account_name` (string), `deal_value` (currency), `stage` (enum), `contact_email` (email), `close_date` (date)
- **Deal Activities** (`deal_activity`): `activity_type` (enum), `summary` (string), `deal_id` (string), `is_completed` (boolean)

## Application Screens
- **Deal Pipeline Board** (`/pipeline-kanban`) — Layout: `kanban_board`
- **Revenue Funnel & Conversion** (`/funnel-analytics`) — Layout: `stat_tiles_with_charts`
- **Account & Deal Directory** (`/account-directory`) — Layout: `master_detail`

## API Endpoints
- `GET /api/sales_deal`
- `POST /api/sales_deal`
- `PUT /api/sales_deal/{item_id}`
- `DELETE /api/sales_deal/{item_id}`
- `GET /api/deal_activity`
- `POST /api/deal_activity`
- `PUT /api/deal_activity/{item_id}`
- `DELETE /api/deal_activity/{item_id}`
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
- `SalesDealModel`
- `DealActivityModel`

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
