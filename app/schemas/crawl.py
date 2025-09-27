from pydantic import BaseModel
from datetime import datetime
from typing import Optional, Dict, List, Any

class CrawlResponse(BaseModel):
    id: int
    project_id: int
    status: str
    started_at: datetime
    completed_at: Optional[datetime]
    pages_crawled: int
    pages_found: int
    total_issues: int
    error_message: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True

class IssueStatistics(BaseModel):
    type: str
    count: int
    affected_pages: List[str]

class PageDetail(BaseModel):
    id: int
    url: str
    title: Optional[str]
    seo_score: Optional[float]
    keywords: Optional[List[str]]
    estimated_traffic: Optional[int]
    action_items: Optional[List[Dict[str, Any]]]
    status_code: int
    load_time_ms: int
    word_count: int

    class Config:
        from_attributes = True

class CrawlReport(BaseModel):
    crawl_id: int
    status: str
    pages_crawled: int
    total_issues: int
    issues_by_severity: Dict[str, int]
    top_issues: List[IssueStatistics]