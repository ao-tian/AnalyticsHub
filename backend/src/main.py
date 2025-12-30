"""
AnalyticsHub - Main FastAPI Application
Similar structure to StellarPoints backend
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(
    title="AnalyticsHub API",
    description="Data analytics platform API",
    version="0.1.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import routers
from .api import analytics, filtered_analytics

# Include routers
app.include_router(analytics.router)
app.include_router(filtered_analytics.router)

@app.get("/")
async def root():
    return {"message": "AnalyticsHub API", "status": "running"}

@app.get("/health")
async def health():
    return {"status": "healthy"}

