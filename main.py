"""
LeadSense — AI Lead Qualification & Sales Intelligence Engine
FastAPI Backend
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from ai_agents.setup import init_agents
from database import init_db
from routers import leads_router, analytics_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    init_agents()          # Configure Gemini via OpenAI-compatible SDK
    await init_db()        # Create DB tables
    print("✅ LeadSense API started — Gemini agents ready")
    yield
    # Shutdown
    print("🛑 LeadSense API shutting down")


app = FastAPI(
    title="LeadSense",
    description="""
## 🎯 AI Lead Qualification & Sales Intelligence Engine

LeadSense automatically:
- **Enriches** lead data with AI-powered intelligence
- **Scores** purchase intent and conversion probability
- **Segments** prospects by readiness (HOT / WARM / NURTURE / COLD)
- **Generates** personalized outreach messages
- **Recommends** the optimal next sales action

Powered by Google Gemini via the OpenAI-compatible API.
    """,
    version="1.0.0",
    lifespan=lifespan,
)

# CORS — adjust origins for production
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(leads_router)
app.include_router(analytics_router)


@app.get("/", tags=["Health"])
async def root():
    return {
        "service": "LeadSense API",
        "version": "1.0.0",
        "status": "online",
        "docs": "/docs",
    }


@app.get("/health", tags=["Health"])
async def health():
    return {"status": "healthy"}
