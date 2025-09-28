from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(200), nullable=False)
    domain = Column(String(255), nullable=False)
    start_url = Column(Text, nullable=False)
    max_pages = Column(Integer, default=50)
    max_depth = Column(Integer, default=3)
    crawl_frequency = Column(String(20), default="manual")
    is_active = Column(Boolean, default=True)
    last_crawled_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    user = relationship("User", back_populates="projects")
    crawls = relationship("Crawl", back_populates="project", cascade="all, delete-orphan")
    ai_todo_analyses = relationship("AITodoAnalysis", back_populates="project", cascade="all, delete-orphan")