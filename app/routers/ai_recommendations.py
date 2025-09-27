"""
AI 기반 SEO 추천 API 라우터
Gemini AI를 활용한 SEO 분석 및 개선 추천
"""

from typing import Dict, Any, List, Optional
from fastapi import APIRouter, HTTPException, Depends, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel

from ..database import get_db
from ..models import Project, Crawl
from ..services.gemini_ai import GeminiAIService, SEOAIAnalyzer
from ..config import settings

router = APIRouter(prefix="/api/ai", tags=["ai-recommendations"])

# Pydantic 모델
class ContentAnalysisRequest(BaseModel):
    content: str
    target_keywords: List[str]
    content_type: str = "webpage"

class CompetitorAnalysisRequest(BaseModel):
    your_content: str
    competitor_contents: List[Dict[str, str]]
    target_keywords: List[str]

@router.get("/seo-recommendations/{project_id}")
async def get_seo_recommendations(
    project_id: int,
    crawl_id: Optional[int] = Query(None, description="특정 크롤링 결과 ID (선택)"),
    db: Session = Depends(get_db)
):
    """
    프로젝트의 SEO 분석 결과를 바탕으로 AI 추천사항 생성
    """
    if not settings.GEMINI_API_KEY:
        raise HTTPException(
            status_code=500,
            detail="Gemini AI API 키가 설정되지 않았습니다"
        )

    # 프로젝트 정보 조회
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="프로젝트를 찾을 수 없습니다")

    # 크롤링 결과 조회 (최신 또는 지정된 크롤링)
    if crawl_id:
        crawl = db.query(Crawl).filter(
            Crawl.id == crawl_id,
            Crawl.project_id == project_id
        ).first()
    else:
        crawl = db.query(Crawl).filter(
            Crawl.project_id == project_id,
            Crawl.status == "completed"
        ).order_by(Crawl.created_at.desc()).first()

    if not crawl:
        raise HTTPException(
            status_code=404,
            detail="완료된 크롤링 결과를 찾을 수 없습니다"
        )

    # 샘플 리포트 데이터 생성 (실제로는 crawl 데이터 사용)
    report = {
        "overall_score": 75,
        "pages_crawled": 10,
        "total_issues": 5,
        "issues_by_severity": {"critical": 1, "high": 2, "medium": 1, "low": 1}
    }

    try:
        # Gemini AI 서비스 초기화
        gemini_service = GeminiAIService(settings.GEMINI_API_KEY)
        ai_analyzer = SEOAIAnalyzer(gemini_service)

        # SEO 분석 데이터 준비
        seo_analysis = {
            "overall_score": report["overall_score"],
            "total_pages": report["pages_crawled"],
            "total_issues": report["total_issues"],
            "issues_by_severity": report["issues_by_severity"],
            "issues": []  # 실제로는 이슈 데이터를 여기에 포함
        }

        # AI 추천사항 생성
        recommendations = await gemini_service.generate_seo_recommendations(
            seo_analysis=seo_analysis,
            project_domain=project.domain,
            project_description=project.description or ""
        )

        return {
            "project_info": {
                "id": project.id,
                "name": project.name,
                "domain": project.domain
            },
            "crawl_info": {
                "id": crawl.id,
                "created_at": crawl.created_at,
                "pages_crawled": report["pages_crawled"],
                "overall_score": report["overall_score"]
            },
            "ai_recommendations": recommendations
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"AI 추천사항 생성 실패: {str(e)}"
        )

@router.post("/content-analysis")
async def analyze_content(
    request: ContentAnalysisRequest
):
    """
    콘텐츠 분석 및 SEO 최적화 제안
    """
    if not settings.GEMINI_API_KEY:
        raise HTTPException(
            status_code=500,
            detail="Gemini AI API 키가 설정되지 않았습니다"
        )

    try:
        gemini_service = GeminiAIService(settings.GEMINI_API_KEY)

        suggestions = await gemini_service.generate_content_suggestions(
            current_content=request.content,
            target_keywords=request.target_keywords,
            content_type=request.content_type
        )

        return {
            "analysis_request": {
                "content_length": len(request.content),
                "target_keywords": request.target_keywords,
                "content_type": request.content_type
            },
            "suggestions": suggestions
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"콘텐츠 분석 실패: {str(e)}"
        )

@router.post("/competitor-analysis")
async def analyze_competitors(
    request: CompetitorAnalysisRequest
):
    """
    경쟁사 콘텐츠 분석 및 차별화 전략 제안
    """
    if not settings.GEMINI_API_KEY:
        raise HTTPException(
            status_code=500,
            detail="Gemini AI API 키가 설정되지 않았습니다"
        )

    try:
        gemini_service = GeminiAIService(settings.GEMINI_API_KEY)

        analysis = await gemini_service.analyze_competitor_content(
            your_content=request.your_content,
            competitor_contents=request.competitor_contents,
            target_keywords=request.target_keywords
        )

        return {
            "analysis_summary": {
                "your_content_length": len(request.your_content),
                "competitors_analyzed": len(request.competitor_contents),
                "target_keywords": request.target_keywords
            },
            "competitive_analysis": analysis
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"경쟁사 분석 실패: {str(e)}"
        )

@router.get("/comprehensive-report/{project_id}")
async def get_comprehensive_report(
    project_id: int,
    crawl_id: Optional[int] = Query(None, description="특정 크롤링 결과 ID (선택)"),
    db: Session = Depends(get_db)
):
    """
    SEO 분석과 AI 추천을 결합한 종합 리포트 생성
    """
    if not settings.GEMINI_API_KEY:
        raise HTTPException(
            status_code=500,
            detail="Gemini AI API 키가 설정되지 않았습니다"
        )

    # 프로젝트 정보 조회
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="프로젝트를 찾을 수 없습니다")

    # 크롤링 결과 조회
    if crawl_id:
        crawl = db.query(Crawl).filter(
            Crawl.id == crawl_id,
            Crawl.project_id == project_id
        ).first()
    else:
        crawl = db.query(Crawl).filter(
            Crawl.project_id == project_id,
            Crawl.status == "completed"
        ).order_by(Crawl.created_at.desc()).first()

    if not crawl:
        raise HTTPException(
            status_code=404,
            detail="완료된 크롤링 결과를 찾을 수 없습니다"
        )

    # 샘플 리포트 데이터 생성 (실제로는 crawl 데이터 사용)
    report = {
        "overall_score": 75,
        "pages_crawled": 10,
        "total_issues": 5,
        "issues_by_severity": {"critical": 1, "high": 2, "medium": 1, "low": 1}
    }

    try:
        # Gemini AI 서비스 초기화
        gemini_service = GeminiAIService(settings.GEMINI_API_KEY)
        ai_analyzer = SEOAIAnalyzer(gemini_service)

        # SEO 분석 데이터 준비
        seo_analysis = {
            "overall_score": report["overall_score"],
            "total_pages": report["pages_crawled"],
            "total_issues": report["total_issues"],
            "issues_by_severity": report["issues_by_severity"],
            "performance_metrics": {
                "avg_load_time": 2.5,
                "mobile_friendly_pages": 8,
                "https_pages": 10
            }
        }

        # 종합 리포트 생성
        comprehensive_report = await ai_analyzer.create_comprehensive_report(
            seo_analysis=seo_analysis,
            project_domain=project.domain,
            project_description=project.description or ""
        )

        return comprehensive_report

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"종합 리포트 생성 실패: {str(e)}"
        )

@router.get("/api-status")
async def get_api_status():
    """
    Gemini AI API 연결 상태 확인
    """
    return {
        "gemini_api_configured": bool(settings.GEMINI_API_KEY),
        "api_key_length": len(settings.GEMINI_API_KEY) if settings.GEMINI_API_KEY else 0,
        "service_status": "active" if settings.GEMINI_API_KEY else "not_configured"
    }