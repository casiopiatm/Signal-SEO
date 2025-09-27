from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class ProjectCreate(BaseModel):
    name: str
    domain: str
    start_url: str
    max_pages: int = 50
    max_depth: int = 3
    crawl_frequency: str = "manual"

class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    max_pages: Optional[int] = None
    max_depth: Optional[int] = None
    crawl_frequency: Optional[str] = None
    is_active: Optional[bool] = None

class ProjectResponse(BaseModel):
    id: int
    user_id: int
    name: str
    domain: str
    start_url: str
    max_pages: int
    max_depth: int
    crawl_frequency: str
    is_active: bool
    last_crawled_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True