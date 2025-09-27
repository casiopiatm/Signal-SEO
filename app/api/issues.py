from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from app.database import get_db
from app.schemas.issue import IssueResponse, IssueUpdate
from app.models.issue import Issue
from app.models.page import Page
from app.models.crawl import Crawl
from app.models.project import Project
from app.models.issue_type import IssueType
from app.models.user import User
from app.core.dependencies import get_current_user

router = APIRouter(prefix="/api/crawls", tags=["Issues"])

@router.get("/{crawl_id}/issues", response_model=List[IssueResponse])
def get_issues(
    crawl_id: int,
    severity: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    issue_status: Optional[str] = Query(None),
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

    query = db.query(Issue).join(Page).filter(Page.crawl_id == crawl_id)

    if severity or category:
        query = query.join(IssueType)
        if severity:
            query = query.filter(IssueType.severity == severity)
        if category:
            query = query.filter(IssueType.category == category)

    if issue_status:
        query = query.filter(Issue.status == issue_status)

    issues = query.all()
    return issues

@router.patch("/issues/{issue_id}", response_model=IssueResponse)
def update_issue_status(
    issue_id: int,
    issue_update: IssueUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    issue = db.query(Issue).join(Page).join(Crawl).join(Project).filter(
        Issue.id == issue_id,
        Project.user_id == current_user.id
    ).first()

    if not issue:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Issue not found"
        )

    issue.status = issue_update.status
    if issue_update.status in ['resolved', 'ignored']:
        issue.resolved_at = datetime.utcnow()

    db.commit()
    db.refresh(issue)

    return issue