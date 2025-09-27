from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Dict, Any
from datetime import datetime, timedelta

from ..database import get_db
from ..models import Project, Crawl, Page, User
from ..core.dependencies import get_current_user
from ..services.naver_datalab import NaverDatalabAPI

router = APIRouter(prefix="/api/strategy", tags=["strategy"])

@router.get("/trend-matcher/{project_id}")
async def trend_matcher(
    project_id: int,
    keywords: str = None,
    period_months: int = 3,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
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

    if keywords:
        keyword_list = [k.strip() for k in keywords.split(',')]
    else:
        keyword_list = [project.name, project.domain.replace('https://', '').replace('www.', '').split('/')[0]]

    from ..config import settings
    naver_api = NaverDatalabAPI(
        client_id=settings.NAVER_CLIENT_ID,
        client_secret=settings.NAVER_CLIENT_SECRET
    )
    end_date = datetime.now().strftime('%Y-%m-%d')
    start_date = (datetime.now() - timedelta(days=period_months * 30)).strftime('%Y-%m-%d')

    try:
        trend_data = await naver_api.get_search_trends(
            keywords=keyword_list,
            start_date=start_date,
            end_date=end_date,
            time_unit="month"
        )
    except Exception as e:
        trend_data = None

    matched_pages = []
    missing_opportunities = []
    recommendations = []

    for keyword in keyword_list:
        keyword_lower = keyword.lower()
        matching_pages = []

        for page in pages:
            title_lower = (page.title or '').lower()
            meta_desc_lower = (page.meta_description or '').lower()
            h1_text = ' '.join(page.h1_tags or [])
            h1_lower = h1_text.lower()

            if keyword_lower in title_lower or keyword_lower in meta_desc_lower or keyword_lower in h1_lower:
                score = 0
                if keyword_lower in title_lower:
                    score += 3
                if keyword_lower in h1_lower:
                    score += 2
                if keyword_lower in meta_desc_lower:
                    score += 1

                matching_pages.append({
                    'page_url': page.url,
                    'page_title': page.title,
                    'score': score,
                    'keyword': keyword
                })

        if matching_pages:
            matched_pages.extend(matching_pages)
        else:
            missing_opportunities.append({
                'keyword': keyword,
                'reason': '이 키워드를 다루는 페이지가 없습니다',
                'priority': 'high'
            })

            if pages:
                top_page = pages[0]
                recommendations.append({
                    'type': 'create_content',
                    'keyword': keyword,
                    'suggestion': f'"{keyword}" 키워드를 중심으로 한 새 페이지 작성을 추천합니다',
                    'alternative': f'{top_page.url} 페이지에 "{keyword}" 키워드 추가 고려'
                })

    trending_keywords = []
    if trend_data and 'results' in trend_data:
        for result in trend_data['results']:
            if 'data' in result and result['data']:
                avg_ratio = sum(d['ratio'] for d in result['data']) / len(result['data'])
                recent_ratio = result['data'][-1]['ratio'] if result['data'] else 0

                trending_keywords.append({
                    'keyword': result['title'],
                    'average_trend': round(avg_ratio, 2),
                    'recent_trend': round(recent_ratio, 2),
                    'is_rising': recent_ratio > avg_ratio
                })

    return {
        'project': {
            'id': project.id,
            'name': project.name,
            'domain': project.domain
        },
        'trending_keywords': trending_keywords,
        'matched_pages': sorted(matched_pages, key=lambda x: x['score'], reverse=True),
        'missing_opportunities': missing_opportunities,
        'recommendations': recommendations,
        'total_pages_analyzed': len(pages),
        'keywords_analyzed': keyword_list
    }

@router.get("/action-plan/{project_id}")
async def get_action_plan(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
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

    from ..models import Issue
    issues = db.query(Issue).filter(
        Issue.crawl_id == latest_crawl.id,
        Issue.status != "resolved"
    ).all()

    high_priority = []
    medium_priority = []
    low_priority = []

    for issue in issues:
        action_item = {
            'id': issue.id,
            'type': issue.issue_type,
            'page': issue.page_url,
            'description': issue.description,
            'severity': issue.severity
        }

        if issue.severity == 'critical':
            high_priority.append(action_item)
        elif issue.severity == 'warning':
            medium_priority.append(action_item)
        else:
            low_priority.append(action_item)

    return {
        'project': {
            'id': project.id,
            'name': project.name
        },
        'high_priority': high_priority,
        'medium_priority': medium_priority,
        'low_priority': low_priority,
        'total_actions': len(issues)
    }