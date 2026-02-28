# 🎯 LeadSense — AI Lead Qualification & Sales Intelligence Engine

FastAPI backend powered by Google Gemini via the OpenAI Agents SDK.

---

## 🚀 Quick Start

### 1. Clone & install dependencies
```bash
cd leadsense
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure environment
```bash
cp .env.example .env
# Edit .env and add your GEMINI_API_KEY
```

### 3. Run the server
```bash
uvicorn main:app --reload --port 8000
```

### 4. Open API docs
```
http://localhost:8000/docs
```

---

## 📡 API Endpoints

### Leads
| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/leads/` | Create a new lead |
| `GET` | `/leads/` | List all leads (filter by status/source) |
| `GET` | `/leads/{id}` | Get lead by ID |
| `PATCH` | `/leads/{id}` | Update lead |
| `DELETE` | `/leads/{id}` | Delete lead |
| `POST` | `/leads/bulk/import` | Bulk import leads |
| `POST` | `/leads/{id}/qualify` | **Run full AI qualification pipeline** |
| `POST` | `/leads/{id}/qualify/async` | Queue qualification (background) |
| `POST` | `/leads/{id}/outreach` | **Generate personalized outreach** |
| `GET` | `/leads/{id}/outreach` | Get all outreach records |
| `POST` | `/leads/{id}/rescore` | Re-run scoring |

### Analytics
| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/analytics/overview` | Full pipeline analytics |
| `GET` | `/analytics/segments` | Segment breakdown with scores |
| `GET` | `/analytics/revenue-forecast` | Expected revenue forecast |
| `GET` | `/analytics/top-leads` | Top 10 highest-scoring leads |

---

## 🧠 AI Pipeline

When you call `POST /leads/{id}/qualify`, the system runs:

```
Lead Data
   ↓
Intelligence Agent (Gemini)
   → Company profiling, buying signals, urgency detection
   ↓
Scoring Agent (Gemini)
   → intent_score, fit_score, budget_score, behavior_score
   → total_score (0-100), conversion_probability
   → Status: HOT | WARM | NURTURE | COLD | DISQUALIFIED
   ↓
Action Recommendation Agent (Gemini)
   → primary_action: CALL_NOW | SEND_DEMO | NURTURE_CAMPAIGN | FOLLOW_UP | IGNORE
   → talking_points, objection_handlers, nurture_sequence
   ↓
Stored in DB + returned to caller
```

### Lead Status Thresholds
| Status | Score Range | Action |
|--------|-------------|--------|
| 🔥 HOT | 80–100 | CALL_NOW |
| 🟠 WARM | 60–79 | SEND_DEMO |
| 🟡 NURTURE | 40–59 | NURTURE_CAMPAIGN |
| 🔵 COLD | 20–39 | FOLLOW_UP |
| ❌ DISQUALIFIED | 0–19 | IGNORE |

---

## 📦 Example Lead Qualification Response

```json
{
  "lead": { "name": "Sarah Chen", "company": "ScaleOps", "team_size": 40 },
  "intelligence": {
    "company_stage": "growth",
    "decision_maker_level": "C-suite",
    "buying_signals": ["automation bottleneck", "scaling pain"],
    "estimated_urgency": "high"
  },
  "scores": {
    "total_score": 92.0,
    "status": "HOT",
    "conversion_probability": 0.87,
    "recommended_action": "CALL_NOW"
  },
  "action_recommendation": {
    "primary_action": "CALL_NOW",
    "timing": "immediate",
    "channel": "phone",
    "talking_points": ["ROI from automation", "Team scaling bottlenecks"]
  }
}
```

---

## 🏗️ Project Structure

```
leadsense/
├── main.py                    # FastAPI app entry point
├── config.py                  # Environment config
├── database.py                # Async SQLAlchemy setup
├── requirements.txt
├── .env.example
├── models/
│   ├── lead.py                # SQLAlchemy ORM models
├── schemas/
│   ├── lead.py                # Pydantic request/response schemas
├── ai_agents/
│   ├── setup.py               # Gemini / OpenAI SDK config
│   ├── intelligence_agent.py  # Lead enrichment AI
│   ├── scoring_agent.py       # Predictive scoring AI
│   ├── outreach_agent.py      # Personalized message generation AI
│   ├── action_agent.py        # Sales action recommendation AI
├── services/
│   ├── lead_service.py        # Business logic + AI orchestration
├── routers/
│   ├── leads.py               # Lead CRUD + AI endpoints
│   ├── analytics.py           # Pipeline analytics endpoints
```

---

## ⚙️ Environment Variables

| Variable | Description |
|----------|-------------|
| `GEMINI_API_KEY` | Your Google Gemini API key |
| `DATABASE_URL` | SQLAlchemy async DB URL (default: SQLite) |
| `APP_ENV` | `development` or `production` |
| `SECRET_KEY` | Secret for session management |

---



Uses **SQLite** by default (zero config). Switch to PostgreSQL for production:

```env
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/leadsense
```

Install PostgreSQL driver: `pip install asyncpg`

## 🔌 Database — Neon PostgreSQL

This project uses **Neon** (serverless PostgreSQL) via `asyncpg`.

The `.env` file is pre-configured. Just add your `GEMINI_API_KEY`:

```env
GEMINI_API_KEY=your_gemini_api_key_here
DATABASE_URL=postgresql+asyncpg://neondb_owner:npg_DCQk8Oc6quen@ep-noisy-tooth-aik7t9ne-pooler.c-4.us-east-1.aws.neon.tech/neondb?ssl=require
```

> **Note:** The URL uses `postgresql+asyncpg://` (not `postgresql://`) so SQLAlchemy uses the async driver. SSL is handled automatically via `ssl=require`.
