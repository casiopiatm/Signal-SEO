from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import auth, projects, crawls, issues
from app.routers import google_auth, ai_recommendations, naver_trends, google_trends, strategy, seo_insights
from app.database import engine, Base

app = FastAPI(
    title="Signal SEO Analysis API",
    description="SEO auto-analysis service that crawls websites and identifies SEO issues",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(projects.router)
app.include_router(crawls.router)
app.include_router(issues.router)
app.include_router(google_auth.router)
app.include_router(ai_recommendations.router)
app.include_router(naver_trends.router)
app.include_router(google_trends.router)
app.include_router(strategy.router)
app.include_router(seo_insights.router)

@app.get("/")
def read_root():
    return {
        "message": "Signal SEO Analysis API",
        "docs": "/docs",
        "version": "1.0.0"
    }

@app.get("/health")
def health_check():
    return {"status": "healthy"}