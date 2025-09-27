from pydantic import BaseModel
from datetime import datetime
from typing import Optional, Dict, Any

class IssueResponse(BaseModel):
    id: int
    page_id: int
    issue_type_id: int
    details: Optional[Dict[str, Any]]
    status: str
    resolved_at: Optional[datetime]
    created_at: datetime

    class Config:
        from_attributes = True

class IssueUpdate(BaseModel):
    status: str