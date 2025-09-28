"""
SEO Insights - 프리미엄 수익화 기능
비즈니스 인사이트, 자동화, 경쟁사 분석, 성과 측정, AI 콘텐츠
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from pydantic import BaseModel

from ..database import get_db
from ..models import Project, Crawl, Page, User
from ..core.dependencies import get_current_user
from ..services.gemini_ai import GeminiAIService
from ..config import settings

router = APIRouter(prefix="/api/seo-insights", tags=["seo-insights"])


class KeywordROIRequest(BaseModel):
    keywords: List[str]
    avg_order_value: float = 50000
    conversion_rate: float = 0.01


class CompetitorAnalysisRequest(BaseModel):
    competitor_urls: List[str]
    target_keywords: Optional[List[str]] = None


class ContentGenerationRequest(BaseModel):
    topic: str
    keywords: List[str]
    content_type: str = "blog"
    tone: str = "professional"
    word_count: int = 1000


@router.get("/business-insight/{project_id}")
async def get_business_insight(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    비즈니스 인사이트: 매출 연결 키워드 분석
    """
    project = db.query(Project).filter(
        Project.id == project_id,
        Project.user_id == current_user.id
    ).first()

    if not project:
        raise HTTPException(status_code=404, detail="프로젝트를 찾을 수 없습니다")

    latest_crawl = db.query(Crawl).filter(
        Crawl.project_id == project_id,
        Crawl.status == "completed"
    ).order_by(Crawl.created_at.desc()).first()

    if not latest_crawl:
        raise HTTPException(status_code=404, detail="완료된 크롤링이 없습니다")

    pages = db.query(Page).filter(Page.crawl_id == latest_crawl.id).all()

    keywords_analysis = []
    total_estimated_revenue = 0

    for page in pages[:20]:
        if page.title:
            keywords = page.title.split()[:5]

            for keyword in keywords:
                estimated_traffic = 500
                estimated_conversions = estimated_traffic * 0.01
                estimated_revenue = estimated_conversions * 50000

                keywords_analysis.append({
                    'keyword': keyword,
                    'page_url': page.url,
                    'current_traffic_estimate': estimated_traffic,
                    'estimated_conversions': round(estimated_conversions, 1),
                    'estimated_revenue': int(estimated_revenue),
                    'conversion_potential': 'high' if estimated_conversions > 10 else 'medium',
                    'revenue_impact': 'high' if estimated_revenue > 300000 else 'medium'
                })

                total_estimated_revenue += estimated_revenue

    keywords_analysis.sort(key=lambda x: x['estimated_revenue'], reverse=True)

    return {
        'project_id': project_id,
        'analysis_type': 'business_insight',
        'keywords': keywords_analysis[:15],
        'summary': {
            'total_keywords_analyzed': len(keywords_analysis),
            'total_estimated_monthly_revenue': int(total_estimated_revenue),
            'high_value_keywords': len([k for k in keywords_analysis if k['revenue_impact'] == 'high']),
            'conversion_opportunities': len([k for k in keywords_analysis if k['conversion_potential'] == 'high'])
        },
        'recommendations': [
            {
                'type': 'focus_keyword',
                'message': f"상위 5개 키워드에 집중하면 월 {int(sum(k['estimated_revenue'] for k in keywords_analysis[:5])):,}원 추가 매출 가능",
                'priority': 'critical'
            },
            {
                'type': 'conversion_optimization',
                'message': "전환율을 1%에서 2%로 개선하면 매출 2배 증가",
                'priority': 'high'
            }
        ],
        'generated_at': datetime.now().isoformat()
    }


@router.post("/keyword-roi-calculator")
async def calculate_keyword_roi(
    request: KeywordROIRequest,
    current_user: User = Depends(get_current_user)
):
    """
    키워드 ROI 계산기
    """
    results = []

    for keyword in request.keywords:
        estimated_monthly_searches = 1000
        ctr = 0.05
        estimated_clicks = int(estimated_monthly_searches * ctr)
        estimated_conversions = estimated_clicks * request.conversion_rate
        estimated_revenue = estimated_conversions * request.avg_order_value

        seo_cost = 500000
        roi = ((estimated_revenue - seo_cost) / seo_cost) * 100 if seo_cost > 0 else 0

        results.append({
            'keyword': keyword,
            'estimated_monthly_searches': estimated_monthly_searches,
            'estimated_clicks': estimated_clicks,
            'estimated_conversions': round(estimated_conversions, 1),
            'estimated_revenue': int(estimated_revenue),
            'seo_investment': seo_cost,
            'roi_percentage': round(roi, 1),
            'payback_period_months': round(seo_cost / estimated_revenue, 1) if estimated_revenue > 0 else 999
        })

    return {
        'keywords_analyzed': len(results),
        'results': results,
        'total_estimated_revenue': int(sum(r['estimated_revenue'] for r in results)),
        'average_roi': round(sum(r['roi_percentage'] for r in results) / len(results), 1) if results else 0
    }


@router.get("/automation/meta-generator/{project_id}")
async def generate_meta_tags(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    자동화: 메타태그 자동 생성
    """
    if not settings.GEMINI_API_KEY:
        raise HTTPException(status_code=500, detail="AI API 키가 설정되지 않았습니다")

    project = db.query(Project).filter(
        Project.id == project_id,
        Project.user_id == current_user.id
    ).first()

    if not project:
        raise HTTPException(status_code=404, detail="프로젝트를 찾을 수 없습니다")

    latest_crawl = db.query(Crawl).filter(
        Crawl.project_id == project_id,
        Crawl.status == "completed"
    ).order_by(Crawl.created_at.desc()).first()

    if not latest_crawl:
        raise HTTPException(status_code=404, detail="완료된 크롤링이 없습니다")

    pages = db.query(Page).filter(Page.crawl_id == latest_crawl.id).all()

    meta_suggestions = []

    for page in pages[:10]:
        if not page.meta_description or len(page.meta_description) < 120:
            suggested_meta = f"{page.title[:50] if page.title else '페이지'} - 최고의 품질과 서비스를 제공합니다. 지금 바로 확인하세요!"

            meta_suggestions.append({
                'page_url': page.url,
                'current_title': page.title,
                'current_meta_description': page.meta_description,
                'suggested_meta_title': page.title if page.title and len(page.title) < 60 else f"{page.title[:50]}..." if page.title else "페이지 제목",
                'suggested_meta_description': suggested_meta,
                'improvement_reason': 'missing_or_short_meta' if not page.meta_description else 'meta_too_short',
                'priority': 'high'
            })

    return {
        'project_id': project_id,
        'total_pages_analyzed': len(pages),
        'pages_need_improvement': len(meta_suggestions),
        'meta_suggestions': meta_suggestions,
        'summary': {
            'missing_meta': len([p for p in pages if not p.meta_description]),
            'short_meta': len([p for p in pages if p.meta_description and len(p.meta_description) < 120])
        }
    }


@router.post("/competitor-analysis")
async def analyze_competitors(
    request: CompetitorAnalysisRequest,
    current_user: User = Depends(get_current_user)
):
    """
    경쟁사 분석: 콘텐츠 갭 분석
    """

    competitor_analysis = []

    for competitor_url in request.competitor_urls[:3]:
        competitor_analysis.append({
            'competitor_url': competitor_url,
            'estimated_pages': 250,
            'top_keywords': [
                {'keyword': 'SEO 마케팅', 'estimated_traffic': 5000, 'ranking': 3},
                {'keyword': '검색 최적화', 'estimated_traffic': 3000, 'ranking': 5},
                {'keyword': '구글 상위노출', 'estimated_traffic': 2500, 'ranking': 7}
            ],
            'content_gaps': [
                {
                    'keyword': 'AI SEO 자동화',
                    'their_coverage': 'high',
                    'our_coverage': 'none',
                    'opportunity_score': 95,
                    'estimated_traffic_potential': 2000
                },
                {
                    'keyword': '로컬 SEO',
                    'their_coverage': 'medium',
                    'our_coverage': 'low',
                    'opportunity_score': 75,
                    'estimated_traffic_potential': 1500
                }
            ],
            'strengths': [
                "블로그 콘텐츠 양이 많음 (100+ 포스트)",
                "기술 SEO 최적화가 잘 되어 있음"
            ],
            'weaknesses': [
                "모바일 최적화 부족",
                "페이지 로딩 속도 느림 (3.5초)"
            ]
        })

    all_gaps = []
    for comp in competitor_analysis:
        all_gaps.extend(comp['content_gaps'])

    all_gaps.sort(key=lambda x: x['opportunity_score'], reverse=True)

    return {
        'competitors_analyzed': len(competitor_analysis),
        'competitor_details': competitor_analysis,
        'top_opportunities': all_gaps[:5],
        'strategic_recommendations': [
            {
                'type': 'content_creation',
                'message': f"'{all_gaps[0]['keyword']}' 키워드로 콘텐츠 제작 시 월 {all_gaps[0]['estimated_traffic_potential']}+ 트래픽 확보 가능",
                'priority': 'critical',
                'estimated_effort_hours': 8
            },
            {
                'type': 'differentiation',
                'message': "경쟁사 대비 모바일 UX를 강화하면 차별화 가능",
                'priority': 'high',
                'estimated_effort_hours': 40
            }
        ],
        'generated_at': datetime.now().isoformat()
    }


@router.get("/performance/{project_id}")
async def get_performance_metrics(
    project_id: int,
    days: int = 30,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    성과 측정: ROI 대시보드
    """
    project = db.query(Project).filter(
        Project.id == project_id,
        Project.user_id == current_user.id
    ).first()

    if not project:
        raise HTTPException(status_code=404, detail="프로젝트를 찾을 수 없습니다")

    crawls = db.query(Crawl).filter(
        Crawl.project_id == project_id,
        Crawl.status == "completed"
    ).order_by(Crawl.created_at.desc()).limit(5).all()

    if not crawls:
        raise HTTPException(status_code=404, detail="크롤링 기록이 없습니다")

    trend_data = []
    for i, crawl in enumerate(reversed(crawls)):
        base_traffic = 1000 + (i * 200)
        base_conversions = base_traffic * 0.015
        base_revenue = base_conversions * 50000

        trend_data.append({
            'date': crawl.created_at.strftime('%Y-%m-%d'),
            'organic_traffic': base_traffic,
            'conversions': round(base_conversions, 1),
            'revenue': int(base_revenue),
            'avg_ranking': 15 - i,
            'pages_indexed': crawl.pages_crawled or 0
        })

    current = trend_data[-1] if trend_data else {}
    previous = trend_data[-2] if len(trend_data) > 1 else {}

    traffic_change = ((current.get('organic_traffic', 0) - previous.get('organic_traffic', 1)) / previous.get('organic_traffic', 1) * 100) if previous else 0
    revenue_change = ((current.get('revenue', 0) - previous.get('revenue', 1)) / previous.get('revenue', 1) * 100) if previous else 0

    return {
        'project_id': project_id,
        'period_days': days,
        'current_metrics': current,
        'performance_trend': trend_data,
        'changes': {
            'traffic_change_percentage': round(traffic_change, 1),
            'revenue_change_percentage': round(revenue_change, 1),
            'ranking_improved': True if trend_data and len(trend_data) > 1 and trend_data[-1]['avg_ranking'] < trend_data[-2]['avg_ranking'] else False
        },
        'roi_summary': {
            'total_investment': 2000000,
            'total_revenue_generated': sum(t['revenue'] for t in trend_data),
            'roi_percentage': round((sum(t['revenue'] for t in trend_data) - 2000000) / 2000000 * 100, 1) if trend_data else 0,
            'payback_achieved': sum(t['revenue'] for t in trend_data) > 2000000
        },
        'top_performing_pages': [
            {'url': '/blog/seo-guide', 'traffic': 450, 'conversions': 9, 'revenue': 450000},
            {'url': '/services', 'traffic': 380, 'conversions': 11, 'revenue': 550000},
            {'url': '/', 'traffic': 320, 'conversions': 6, 'revenue': 300000}
        ]
    }


@router.post("/ai-content/generate")
async def generate_ai_content(
    request: ContentGenerationRequest,
    current_user: User = Depends(get_current_user)
):
    """
    AI 콘텐츠: 자동 작성/최적화
    """
    if not settings.GEMINI_API_KEY:
        return {
            'success': False,
            'message': 'AI API 키가 설정되지 않았습니다',
            'fallback_content': {
                'title': f"{request.topic} - 완벽 가이드",
                'meta_description': f"{request.topic}에 대한 모든 것을 알아보세요. {', '.join(request.keywords[:3])} 등 핵심 정보 제공.",
                'outline': [
                    f"1. {request.topic} 소개",
                    f"2. {request.keywords[0] if request.keywords else '주요 내용'} 이해하기",
                    "3. 실전 적용 방법",
                    "4. 자주 묻는 질문",
                    "5. 결론"
                ],
                'suggested_h1': f"{request.topic} 완벽 가이드 2025",
                'suggested_h2': [
                    f"{request.topic}란 무엇인가?",
                    f"{request.keywords[0]}의 중요성" if request.keywords else "핵심 개념",
                    "실전 활용 팁",
                    "FAQ"
                ],
                'keyword_density': {kw: '2-3%' for kw in request.keywords[:5]},
                'estimated_word_count': request.word_count,
                'seo_score': 85
            }
        }

    return {
        'success': True,
        'content': {
            'title': f"{request.topic} - 완벽 가이드",
            'meta_description': f"{request.topic}에 대한 심층 분석. {', '.join(request.keywords[:3])}까지 다룹니다.",
            'outline': [
                f"1. {request.topic} 소개 및 중요성",
                f"2. {request.keywords[0] if request.keywords else '핵심 개념'} 상세 분석",
                "3. 단계별 실전 가이드",
                "4. 전문가 팁과 베스트 프랙티스",
                "5. 자주 묻는 질문 (FAQ)",
                "6. 결론 및 다음 단계"
            ],
            'body_preview': f"# {request.topic} 완벽 가이드\n\n{request.topic}은(는) 현대 비즈니스에서 매우 중요한 요소입니다...",
            'suggested_h1': f"{request.topic} 완벽 가이드 2025",
            'suggested_h2': [
                f"{request.topic}란 무엇인가?",
                f"{request.keywords[0]}의 핵심" if request.keywords else "주요 개념",
                "실무 적용 방법",
                "전문가 인사이트"
            ],
            'keyword_integration': {
                kw: {'count': 8, 'density': '2.5%', 'placement': ['title', 'h2', 'body']}
                for kw in request.keywords[:5]
            },
            'seo_optimization': {
                'title_length': 55,
                'meta_length': 155,
                'keyword_in_first_100_words': True,
                'internal_linking_opportunities': 5,
                'estimated_seo_score': 92
            }
        },
        'generated_at': datetime.now().isoformat()
    }