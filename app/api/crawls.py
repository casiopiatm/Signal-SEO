from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime
from typing import List
from app.database import get_db
from app.schemas.crawl import CrawlResponse, CrawlReport, IssueStatistics, PageDetail
from app.models.project import Project
from app.models.crawl import Crawl
from app.models.page import Page
from app.models.issue import Issue
from app.models.issue_type import IssueType
from app.models.user import User
from app.core.dependencies import get_current_user
from app.services.crawler import PlaywrightCrawler
from app.services.seo_analyzer import SEOAnalyzer

router = APIRouter(prefix="/api", tags=["Crawls"])

async def run_crawl_async(crawl_id: int, project_id: int, start_url: str, max_pages: int, max_depth: int, domain: str):
    from app.database import SessionLocal
    db = SessionLocal()

    try:
        crawl = db.query(Crawl).filter(Crawl.id == crawl_id).first()
        if not crawl:
            return

        crawler = PlaywrightCrawler(domain, max_pages, max_depth)
        pages_data = await crawler.crawl_website(start_url)

        analyzer = SEOAnalyzer(db)

        for page_data in pages_data:
            issues = analyzer.analyze_page(page_data)

            keywords = analyzer.extract_keywords(page_data)
            seo_score = analyzer.calculate_seo_score(page_data, issues)
            estimated_traffic = analyzer.estimate_traffic(seo_score, keywords)
            action_items = analyzer.generate_action_items(page_data, seo_score)

            new_page = Page(
                crawl_id=crawl_id,
                url=page_data.url,
                title=page_data.title,
                meta_description=page_data.meta_description,
                h1_tags=page_data.h1_tags,
                canonical_url=page_data.canonical_url,
                has_schema_markup=page_data.has_schema_markup,
                schema_types=page_data.schema_types,
                load_time_ms=page_data.load_time_ms,
                page_size_kb=page_data.page_size_kb,
                has_viewport_meta=page_data.has_viewport_meta,
                total_images=page_data.total_images,
                images_without_alt=page_data.images_without_alt,
                internal_links=page_data.internal_links,
                external_links=page_data.external_links,
                broken_links=page_data.broken_links,
                status_code=page_data.status_code,
                redirect_chain=page_data.redirect_chain,
                word_count=page_data.word_count,
                lang=page_data.lang,
                seo_score=seo_score,
                keywords=keywords,
                estimated_traffic=estimated_traffic,
                action_items=action_items
            )
            db.add(new_page)
            db.flush()

            for issue_data in issues:
                if issue_data:
                    new_issue = Issue(
                        page_id=new_page.id,
                        issue_type_id=issue_data['issue_type_id'],
                        details=issue_data['details']
                    )
                    db.add(new_issue)

        total_issues = db.query(Issue).join(Page).filter(Page.crawl_id == crawl_id).count()

        crawl.status = 'completed'
        crawl.completed_at = datetime.utcnow()
        crawl.pages_crawled = len(pages_data)
        crawl.pages_found = len(pages_data)
        crawl.total_issues = total_issues

        project = db.query(Project).filter(Project.id == project_id).first()
        if project:
            project.last_crawled_at = datetime.utcnow()

        db.commit()

    except Exception as e:
        crawl = db.query(Crawl).filter(Crawl.id == crawl_id).first()
        if crawl:
            crawl.status = 'failed'
            crawl.error_message = str(e)
            crawl.error_log = {'error': str(e)}
            db.commit()

    finally:
        db.close()

def run_crawl_task(crawl_id: int, project_id: int, start_url: str, max_pages: int, max_depth: int, domain: str):
    import asyncio
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)

    loop.run_until_complete(run_crawl_async(crawl_id, project_id, start_url, max_pages, max_depth, domain))

@router.post("/projects/{project_id}/crawl", response_model=CrawlResponse, status_code=status.HTTP_201_CREATED)
async def start_crawl(
    project_id: int,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    project = db.query(Project).filter(
        Project.id == project_id,
        Project.user_id == current_user.id
    ).first()

    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )

    new_crawl = Crawl(
        project_id=project_id,
        status='running'
    )
    db.add(new_crawl)
    db.commit()
    db.refresh(new_crawl)

    background_tasks.add_task(
        run_crawl_task,
        new_crawl.id,
        project_id,
        project.start_url,
        project.max_pages,
        project.max_depth,
        project.domain
    )

    return new_crawl

@router.get("/crawls/{crawl_id}", response_model=CrawlResponse)
def get_crawl_status(
    crawl_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    crawl = db.query(Crawl).join(Project).filter(
        Crawl.id == crawl_id,
        Project.user_id == current_user.id
    ).first()

    if not crawl:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Crawl not found"
        )

    return crawl

@router.get("/crawls/{crawl_id}/report", response_model=CrawlReport)
def get_crawl_report(
    crawl_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    crawl = db.query(Crawl).join(Project).filter(
        Crawl.id == crawl_id,
        Project.user_id == current_user.id
    ).first()

    if not crawl:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Crawl not found"
        )

    issues_by_severity = db.query(
        IssueType.severity,
        func.count(Issue.id)
    ).join(Issue).join(Page).filter(
        Page.crawl_id == crawl_id
    ).group_by(IssueType.severity).all()

    severity_dict = {severity: count for severity, count in issues_by_severity}

    top_issues_query = db.query(
        IssueType.code,
        IssueType.name,
        func.count(Issue.id).label('count')
    ).join(Issue).join(Page).filter(
        Page.crawl_id == crawl_id
    ).group_by(IssueType.code, IssueType.name).order_by(func.count(Issue.id).desc()).limit(10).all()

    top_issues = []
    for issue_code, issue_name, count in top_issues_query:
        pages_with_issue = db.query(Page.url).join(Issue).join(IssueType).filter(
            Page.crawl_id == crawl_id,
            IssueType.code == issue_code
        ).limit(5).all()

        affected_pages = [page[0] for page in pages_with_issue]

        top_issues.append(IssueStatistics(
            type=issue_name,
            count=count,
            affected_pages=affected_pages
        ))

    return CrawlReport(
        crawl_id=crawl.id,
        status=crawl.status,
        pages_crawled=crawl.pages_crawled,
        total_issues=crawl.total_issues,
        issues_by_severity=severity_dict,
        top_issues=top_issues
    )

@router.get("/crawls/{crawl_id}/pages", response_model=List[PageDetail])
def get_crawl_pages(
    crawl_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    crawl = db.query(Crawl).join(Project).filter(
        Crawl.id == crawl_id,
        Project.user_id == current_user.id
    ).first()

    if not crawl:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Crawl not found"
        )

    pages = db.query(Page).filter(Page.crawl_id == crawl_id).order_by(Page.seo_score.desc()).all()

    return pages

@router.get("/crawls/{crawl_id}/statistics")
def get_crawl_statistics(
    crawl_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    crawl = db.query(Crawl).join(Project).filter(
        Crawl.id == crawl_id,
        Project.user_id == current_user.id
    ).first()

    if not crawl:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Crawl not found"
        )

    pages = db.query(Page).filter(Page.crawl_id == crawl_id).all()

    if not pages:
        return {
            "total_pages": 0,
            "avg_seo_score": 0,
            "total_estimated_traffic": 0,
            "score_distribution": {},
            "avg_load_time": 0,
            "avg_word_count": 0,
            "pages_with_issues": 0
        }

    seo_scores = [p.seo_score for p in pages if p.seo_score is not None]
    avg_seo_score = sum(seo_scores) / len(seo_scores) if seo_scores else 0

    traffic_estimates = [p.estimated_traffic for p in pages if p.estimated_traffic is not None]
    total_estimated_traffic = sum(traffic_estimates) if traffic_estimates else 0

    score_ranges = {
        "excellent": len([s for s in seo_scores if s >= 90]),
        "good": len([s for s in seo_scores if 80 <= s < 90]),
        "fair": len([s for s in seo_scores if 60 <= s < 80]),
        "poor": len([s for s in seo_scores if s < 60])
    }

    load_times = [p.load_time_ms for p in pages if p.load_time_ms is not None]
    avg_load_time = sum(load_times) / len(load_times) if load_times else 0

    word_counts = [p.word_count for p in pages if p.word_count is not None]
    avg_word_count = sum(word_counts) / len(word_counts) if word_counts else 0

    pages_with_issues = db.query(Page.id).join(Issue).filter(
        Page.crawl_id == crawl_id
    ).distinct().count()

    return {
        "total_pages": len(pages),
        "avg_seo_score": round(avg_seo_score, 1),
        "total_estimated_traffic": total_estimated_traffic,
        "score_distribution": score_ranges,
        "avg_load_time": round(avg_load_time, 0),
        "avg_word_count": round(avg_word_count, 0),
        "pages_with_issues": pages_with_issues,
        "top_keywords": get_top_keywords(pages),
        "score_breakdown": {
            "title_optimization": calculate_title_score(pages),
            "meta_description": calculate_meta_score(pages),
            "content_quality": calculate_content_score(pages),
            "technical_seo": calculate_technical_score(pages),
            "performance": calculate_performance_score(pages)
        }
    }

def get_top_keywords(pages):
    from collections import Counter
    all_keywords = []
    for page in pages:
        if page.keywords:
            all_keywords.extend(page.keywords)

    if not all_keywords:
        return []

    keyword_counts = Counter(all_keywords)
    return [{"keyword": k, "count": c} for k, c in keyword_counts.most_common(20)]

def calculate_title_score(pages):
    scores = []
    for page in pages:
        score = 100
        if not page.title:
            score = 0
        elif len(page.title) < 30 or len(page.title) > 60:
            score = 60
        scores.append(score)
    return round(sum(scores) / len(scores), 1) if scores else 0

def calculate_meta_score(pages):
    scores = []
    for page in pages:
        score = 100
        if not page.meta_description:
            score = 0
        elif len(page.meta_description) < 120 or len(page.meta_description) > 160:
            score = 60
        scores.append(score)
    return round(sum(scores) / len(scores), 1) if scores else 0

def calculate_content_score(pages):
    scores = []
    for page in pages:
        score = 100
        if page.word_count < 300:
            score = max(0, (page.word_count / 300) * 100)
        scores.append(score)
    return round(sum(scores) / len(scores), 1) if scores else 0

def calculate_technical_score(pages):
    scores = []
    for page in pages:
        score = 100
        if not page.has_viewport_meta:
            score -= 25
        if not page.canonical_url:
            score -= 25
        if not page.has_schema_markup:
            score -= 25
        if not page.url.startswith('https://'):
            score -= 25
        scores.append(max(0, score))
    return round(sum(scores) / len(scores), 1) if scores else 0

def calculate_performance_score(pages):
    scores = []
    for page in pages:
        if page.load_time_ms <= 1000:
            score = 100
        elif page.load_time_ms <= 2000:
            score = 80
        elif page.load_time_ms <= 3000:
            score = 60
        else:
            score = 40
        scores.append(score)
    return round(sum(scores) / len(scores), 1) if scores else 0