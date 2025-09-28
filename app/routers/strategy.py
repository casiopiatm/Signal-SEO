from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta

from ..database import get_db
from ..models import Project, Crawl, Page, User, AITodoAnalysis, AITodo
from ..core.dependencies import get_current_user
from ..services.naver_datalab import NaverDatalabAPI
from ..services.ai_todo_generator import AITodoGenerator, TodoEnhancer
from ..services.task_prioritizer import TaskPrioritizer, ROICalculator
from ..config import settings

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

@router.post("/ai-todos/{project_id}")
async def generate_ai_todos(
    project_id: int,
    keywords: Optional[str] = None,
    period_months: int = 3,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not settings.GEMINI_API_KEY:
        raise HTTPException(
            status_code=500,
            detail="Gemini AI API 키가 설정되지 않았습니다"
        )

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

    trend_match_data = {
        'trending_keywords': trending_keywords,
        'matched_pages': matched_pages,
        'missing_opportunities': missing_opportunities
    }

    crawl_data_summary = {
        'total_pages': len(pages),
        'pages': [
            {
                'url': p.url,
                'title': p.title,
                'meta_description': p.meta_description,
                'h1_tags': p.h1_tags
            }
            for p in pages[:20]
        ]
    }

    project_info = {
        'id': project.id,
        'name': project.name,
        'domain': project.domain
    }

    historical_metrics = {
        'avg_ctr': 0.02,
        'conversion_rate': 0.01,
        'avg_order_value': 50000
    }

    ai_generator = AITodoGenerator(settings.GEMINI_API_KEY)

    todos = await ai_generator.generate_todos(
        trend_data=trend_match_data,
        crawl_data=crawl_data_summary,
        project_info=project_info,
        historical_metrics=historical_metrics
    )

    prioritizer = TaskPrioritizer(hourly_cost=50000)
    todos_enriched = prioritizer.enrich_todos_with_priority(todos)
    todos_sorted = prioritizer.sort_todos(todos_enriched)

    priority_summary = prioritizer.get_priority_summary(todos_sorted)

    ai_analysis = AITodoAnalysis(
        project_id=project.id,
        total_estimated_revenue=priority_summary['total_estimated_revenue'],
        total_estimated_traffic=priority_summary['total_estimated_traffic'],
        total_effort_hours=priority_summary['total_effort_hours'],
        average_roi=priority_summary['average_roi'],
        estimated_timeline_days=priority_summary['estimated_timeline_days'],
        priority_breakdown=priority_summary['priority_breakdown'],
        trend_context={
            'trending_keywords': trending_keywords,
            'missing_opportunities': missing_opportunities,
            'total_pages_analyzed': len(pages)
        }
    )
    db.add(ai_analysis)
    db.flush()

    for todo in todos_sorted:
        ai_todo = AITodo(
            id=todo['id'],
            analysis_id=ai_analysis.id,
            title=todo['title'],
            type=todo['type'],
            priority=todo['priority'],
            keyword=todo['keyword'],
            reason=todo['reason'],
            estimated_traffic_gain=todo['estimated_traffic_gain'],
            estimated_conversions=todo['estimated_conversions'],
            estimated_revenue=todo['estimated_revenue'],
            effort_hours=todo['effort_hours'],
            confidence=todo['confidence'],
            roi=todo['roi'],
            roi_score=todo.get('roi_score', 0),
            priority_score=todo.get('priority_score', 0),
            steps=todo['steps'],
            meta_title=todo.get('meta_title'),
            meta_description=todo.get('meta_description'),
            suggested_h1=todo.get('suggested_h1'),
            suggested_publish_date=todo.get('suggested_publish_date'),
            target_url=todo.get('target_url')
        )
        db.add(ai_todo)

    db.commit()
    db.refresh(ai_analysis)

    return {
        'analysis_id': ai_analysis.id,
        'project': project_info,
        'todos': todos_sorted,
        'summary': priority_summary,
        'trend_context': {
            'trending_keywords': trending_keywords,
            'missing_opportunities': missing_opportunities,
            'total_pages_analyzed': len(pages)
        },
        'generated_at': ai_analysis.generated_at.isoformat()
    }

@router.get("/ai-todos/{project_id}/latest")
async def get_latest_ai_todos(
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

    latest_analysis = db.query(AITodoAnalysis).filter(
        AITodoAnalysis.project_id == project_id
    ).order_by(AITodoAnalysis.created_at.desc()).first()

    if not latest_analysis:
        return {
            'has_data': False,
            'message': 'AI TODO 분석 기록이 없습니다'
        }

    todos = db.query(AITodo).filter(
        AITodo.analysis_id == latest_analysis.id
    ).all()

    todos_list = [{
        'id': todo.id,
        'title': todo.title,
        'type': todo.type,
        'priority': todo.priority,
        'keyword': todo.keyword,
        'reason': todo.reason,
        'estimated_traffic_gain': todo.estimated_traffic_gain,
        'estimated_conversions': todo.estimated_conversions,
        'estimated_revenue': todo.estimated_revenue,
        'effort_hours': todo.effort_hours,
        'confidence': todo.confidence,
        'roi': todo.roi,
        'roi_score': todo.roi_score,
        'priority_score': todo.priority_score,
        'steps': todo.steps,
        'meta_title': todo.meta_title,
        'meta_description': todo.meta_description,
        'suggested_h1': todo.suggested_h1,
        'suggested_publish_date': todo.suggested_publish_date,
        'target_url': todo.target_url,
        'status': todo.status
    } for todo in todos]

    return {
        'has_data': True,
        'analysis_id': latest_analysis.id,
        'project': {
            'id': project.id,
            'name': project.name,
            'domain': project.domain
        },
        'todos': todos_list,
        'summary': {
            'total_todos': len(todos_list),
            'priority_breakdown': latest_analysis.priority_breakdown,
            'total_estimated_revenue': latest_analysis.total_estimated_revenue,
            'total_estimated_traffic': latest_analysis.total_estimated_traffic,
            'total_effort_hours': latest_analysis.total_effort_hours,
            'average_roi': latest_analysis.average_roi,
            'estimated_timeline_days': latest_analysis.estimated_timeline_days
        },
        'trend_context': latest_analysis.trend_context,
        'generated_at': latest_analysis.generated_at.isoformat()
    }