import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .models import (
    Campaign, CampaignRequest, Strategy, StrategyRequest, Trend, TrendRequest,
)
from .provider import get_provider

app = FastAPI(title="VYBE AI Service", version="0.2.0")
provider = get_provider(os.getenv("VYBE_AI_PROVIDER", "demo").strip().lower())
origins = os.getenv("VYBE_CORS_ORIGINS", "http://localhost:3000,http://localhost:5173")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in origins.split(",") if origin.strip()],
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


@app.get("/")
def root():
    return {"service": "VYBE AI", "status": "running"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/api/ai/campaign")
def campaign(data: CampaignRequest) -> Campaign:
    return provider.campaign(data)


@app.post("/api/ai/explain-trend")
def explain_trend(data: TrendRequest) -> Trend:
    return provider.explain_trend(data)


@app.post("/api/ai/strategy")
def strategy(data: StrategyRequest) -> Strategy:
    return provider.strategy(data)
