"""
네이버 검색어 트렌드 API 라우터
네이버 데이터랩을 활용한 검색 트렌드 분석
"""

from typing import Dict, Any, List, Optional
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from datetime import datetime, timedelta

from ..services.naver_datalab import NaverDatalabAPI, NaverTrendAnalyzer
from ..config import settings

router = APIRouter(prefix="/api/naver", tags=["naver-trends"])

# Pydantic 모델
class TrendRequest(BaseModel):
    keywords: List[str]
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    time_unit: str = "month"
    device: str = ""
    ages: Optional[List[str]] = None
    gender: str = ""

@router.post("/search-trends")
async def get_search_trends(request: TrendRequest):
    """
    네이버 검색어 트렌드 데이터 조회
    """
    if not settings.NAVER_CLIENT_ID or not settings.NAVER_CLIENT_SECRET:
        raise HTTPException(
            status_code=500,
            detail="네이버 API 키가 설정되지 않았습니다"
        )

    # 기본 날짜 설정 (최근 1년)
    if not request.start_date or not request.end_date:
        end_date = datetime.now()
        start_date = end_date - timedelta(days=365)
        start_date_str = start_date.strftime('%Y-%m-%d')
        end_date_str = end_date.strftime('%Y-%m-%d')
    else:
        start_date_str = request.start_date
        end_date_str = request.end_date

    try:
        naver_api = NaverDatalabAPI(
            client_id=settings.NAVER_CLIENT_ID,
            client_secret=settings.NAVER_CLIENT_SECRET
        )

        # 트렌드 데이터 조회
        trend_data = await naver_api.get_search_trends(
            keywords=request.keywords,
            start_date=start_date_str,
            end_date=end_date_str,
            time_unit=request.time_unit,
            device=request.device,
            ages=request.ages,
            gender=request.gender
        )

        # 트렌드 분석
        analyzer = NaverTrendAnalyzer()
        analysis = analyzer.analyze_trend_patterns(trend_data)
        seasonal_patterns = analyzer.detect_seasonal_patterns(trend_data)
        recommendations = analyzer.get_keyword_recommendations(analysis, request.keywords)

        return {
            "request_info": {
                "keywords": request.keywords,
                "period": f"{start_date_str} ~ {end_date_str}",
                "time_unit": request.time_unit,
                "filters": {
                    "device": request.device,
                    "ages": request.ages,
                    "gender": request.gender
                }
            },
            "raw_data": trend_data,
            "analysis": analysis,
            "seasonal_patterns": seasonal_patterns,
            "keyword_recommendations": recommendations
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"네이버 트렌드 분석 실패: {str(e)}"
        )

@router.post("/shopping-trends")
async def get_shopping_trends(request: TrendRequest):
    """
    네이버 쇼핑 인사이트 트렌드 데이터 조회
    """
    if not settings.NAVER_CLIENT_ID or not settings.NAVER_CLIENT_SECRET:
        raise HTTPException(
            status_code=500,
            detail="네이버 API 키가 설정되지 않았습니다"
        )

    # 기본 날짜 설정
    if not request.start_date or not request.end_date:
        end_date = datetime.now()
        start_date = end_date - timedelta(days=365)
        start_date_str = start_date.strftime('%Y-%m-%d')
        end_date_str = end_date.strftime('%Y-%m-%d')
    else:
        start_date_str = request.start_date
        end_date_str = request.end_date

    try:
        naver_api = NaverDatalabAPI(
            client_id=settings.NAVER_CLIENT_ID,
            client_secret=settings.NAVER_CLIENT_SECRET
        )

        # 쇼핑 트렌드 데이터 조회
        shopping_data = await naver_api.get_shopping_trends(
            keywords=request.keywords,
            start_date=start_date_str,
            end_date=end_date_str,
            time_unit=request.time_unit,
            device=request.device,
            ages=request.ages,
            gender=request.gender
        )

        # 트렌드 분석
        analyzer = NaverTrendAnalyzer()
        analysis = analyzer.analyze_trend_patterns(shopping_data)

        return {
            "request_info": {
                "keywords": request.keywords,
                "period": f"{start_date_str} ~ {end_date_str}",
                "analysis_type": "shopping_trends"
            },
            "raw_data": shopping_data,
            "analysis": analysis
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"네이버 쇼핑 트렌드 분석 실패: {str(e)}"
        )

@router.get("/api-status")
async def get_naver_api_status():
    """
    네이버 API 연결 상태 확인
    """
    return {
        "naver_api_configured": bool(settings.NAVER_CLIENT_ID and settings.NAVER_CLIENT_SECRET),
        "client_id_length": len(settings.NAVER_CLIENT_ID) if settings.NAVER_CLIENT_ID else 0,
        "service_status": "active" if settings.NAVER_CLIENT_ID and settings.NAVER_CLIENT_SECRET else "not_configured",
        "available_endpoints": [
            "/search-trends",
            "/shopping-trends"
        ]
    }

@router.get("/trend-analysis/{project_id}")
async def get_project_trend_analysis(
    project_id: int,
    keywords: str = Query(..., description="분석할 키워드 (쉼표로 구분)"),
    period_months: int = Query(12, description="분석 기간 (개월)")
):
    """
    프로젝트별 맞춤 트렌드 분석
    """
    if not settings.NAVER_CLIENT_ID or not settings.NAVER_CLIENT_SECRET:
        raise HTTPException(
            status_code=500,
            detail="네이버 API 키가 설정되지 않았습니다"
        )

    # 키워드 파싱
    keyword_list = [kw.strip() for kw in keywords.split(',') if kw.strip()]
    if not keyword_list:
        raise HTTPException(
            status_code=400,
            detail="최소 1개 이상의 키워드가 필요합니다"
        )

    # 날짜 설정
    end_date = datetime.now()
    start_date = end_date - timedelta(days=period_months * 30)

    try:
        naver_api = NaverDatalabAPI(
            client_id=settings.NAVER_CLIENT_ID,
            client_secret=settings.NAVER_CLIENT_SECRET
        )

        # 트렌드 데이터 조회
        trend_data = await naver_api.get_search_trends(
            keywords=keyword_list,
            start_date=start_date.strftime('%Y-%m-%d'),
            end_date=end_date.strftime('%Y-%m-%d'),
            time_unit="month"
        )

        # 분석 수행
        analyzer = NaverTrendAnalyzer()
        analysis = analyzer.analyze_trend_patterns(trend_data)
        seasonal_patterns = analyzer.detect_seasonal_patterns(trend_data)
        recommendations = analyzer.get_keyword_recommendations(analysis, keyword_list)

        return {
            "project_id": project_id,
            "analysis_summary": {
                "keywords_analyzed": len(keyword_list),
                "period_months": period_months,
                "trend_summary": analysis.get("trend_summary", ""),
                "total_recommendations": len(recommendations)
            },
            "keyword_performance": analysis.get("keyword_comparison", []),
            "growth_trends": analysis.get("growth_trends", []),
            "peak_periods": analysis.get("peak_periods", []),
            "seasonal_patterns": seasonal_patterns,
            "recommendations": recommendations,
            "chart_data": trend_data.get("results", [])
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"프로젝트 트렌드 분석 실패: {str(e)}"
        )