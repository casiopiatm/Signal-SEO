"""
구글 트렌드 API 라우터
"""

from typing import List, Optional
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

from ..services.google_trends import GoogleTrendsAPI, GoogleTrendsAnalyzer

router = APIRouter(prefix="/api/google-trends", tags=["google-trends"])


class TrendRequest(BaseModel):
    keywords: List[str]
    timeframe: str = "today 12-m"
    geo: str = "KR"


@router.post("/interest-over-time")
async def get_interest_over_time(request: TrendRequest):
    """
    구글 트렌드: 시간별 관심도 조회
    """
    try:
        google_trends = GoogleTrendsAPI()
        trend_data = await google_trends.get_interest_over_time(
            keywords=request.keywords,
            timeframe=request.timeframe,
            geo=request.geo
        )

        analyzer = GoogleTrendsAnalyzer()
        analysis = analyzer.analyze_trend_patterns(trend_data)

        return {
            "request_info": {
                "keywords": request.keywords,
                "timeframe": request.timeframe,
                "geo": request.geo
            },
            "raw_data": trend_data,
            "analysis": analysis
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"구글 트렌드 조회 실패: {str(e)}"
        )


@router.post("/interest-by-region")
async def get_interest_by_region(request: TrendRequest):
    """
    구글 트렌드: 지역별 관심도 조회
    """
    try:
        google_trends = GoogleTrendsAPI()
        region_data = await google_trends.get_interest_by_region(
            keywords=request.keywords,
            timeframe=request.timeframe
        )

        return {
            "request_info": {
                "keywords": request.keywords,
                "timeframe": request.timeframe
            },
            "data": region_data
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"지역별 관심도 조회 실패: {str(e)}"
        )


@router.post("/related-queries")
async def get_related_queries(request: TrendRequest):
    """
    구글 트렌드: 연관 검색어 조회
    """
    try:
        google_trends = GoogleTrendsAPI()
        related_data = await google_trends.get_related_queries(
            keywords=request.keywords,
            timeframe=request.timeframe,
            geo=request.geo
        )

        return {
            "request_info": {
                "keywords": request.keywords,
                "timeframe": request.timeframe,
                "geo": request.geo
            },
            "data": related_data
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"연관 검색어 조회 실패: {str(e)}"
        )


@router.get("/trending-searches")
async def get_trending_searches(geo: str = Query("south_korea", description="국가 (south_korea, united_states 등)")):
    """
    구글 트렌드: 실시간 인기 검색어 조회
    """
    try:
        google_trends = GoogleTrendsAPI()
        trending_data = await google_trends.get_trending_searches(geo=geo)

        return {
            "geo": geo,
            "data": trending_data
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"인기 검색어 조회 실패: {str(e)}"
        )


@router.get("/trend-analysis/{project_id}")
async def get_project_google_trend_analysis(
    project_id: int,
    keywords: str = Query(..., description="분석할 키워드 (쉼표로 구분)"),
    timeframe: str = Query("today 12-m", description="기간 (today 3-m, today 12-m, today 5-y)")
):
    """
    프로젝트별 구글 트렌드 분석
    """
    keyword_list = [kw.strip() for kw in keywords.split(',') if kw.strip()]

    if not keyword_list:
        raise HTTPException(
            status_code=400,
            detail="최소 1개 이상의 키워드가 필요합니다"
        )

    try:
        google_trends = GoogleTrendsAPI()

        interest_data = await google_trends.get_interest_over_time(
            keywords=keyword_list,
            timeframe=timeframe,
            geo='KR'
        )

        related_data = await google_trends.get_related_queries(
            keywords=keyword_list,
            timeframe=timeframe,
            geo='KR'
        )

        analyzer = GoogleTrendsAnalyzer()
        analysis = analyzer.analyze_trend_patterns(interest_data)

        return {
            "project_id": project_id,
            "analysis_summary": {
                "keywords_analyzed": len(keyword_list),
                "timeframe": timeframe,
                "trend_summary": analysis.get("trend_summary", ""),
                "total_keywords": len(keyword_list)
            },
            "interest_over_time": interest_data.get("results", []),
            "keyword_performance": analysis.get("keyword_comparison", []),
            "growth_trends": analysis.get("growth_trends", []),
            "peak_periods": analysis.get("peak_periods", []),
            "related_queries": related_data.get("results", [])
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"구글 트렌드 분석 실패: {str(e)}"
        )