from sqlalchemy import Column, Integer, String, Float, DateTime, Text, JSON, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class AITodoAnalysis(Base):
    """AI TODO 분석 결과 저장"""
    __tablename__ = "ai_todo_analyses"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)

    total_estimated_revenue = Column(Integer, default=0)
    total_estimated_traffic = Column(Integer, default=0)
    total_effort_hours = Column(Float, default=0)
    average_roi = Column(Float, default=0)
    estimated_timeline_days = Column(Integer, default=0)

    priority_breakdown = Column(JSON)
    trend_context = Column(JSON)

    generated_at = Column(DateTime(timezone=True), server_default=func.now())
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    project = relationship("Project", back_populates="ai_todo_analyses")
    todos = relationship("AITodo", back_populates="analysis", cascade="all, delete-orphan")


class AITodo(Base):
    """개별 AI TODO 항목"""
    __tablename__ = "ai_todos"

    id = Column(String(100), primary_key=True)
    analysis_id = Column(Integer, ForeignKey("ai_todo_analyses.id", ondelete="CASCADE"), nullable=False, index=True)

    title = Column(String(500), nullable=False)
    type = Column(String(50))
    priority = Column(String(20))
    keyword = Column(String(200))
    reason = Column(Text)

    estimated_traffic_gain = Column(Integer, default=0)
    estimated_conversions = Column(Float, default=0)
    estimated_revenue = Column(Integer, default=0)
    effort_hours = Column(Float, default=0)
    confidence = Column(Float, default=0.7)
    roi = Column(Float, default=0)
    roi_score = Column(Float, default=0)
    priority_score = Column(Float, default=0)

    steps = Column(JSON)
    meta_title = Column(String(200))
    meta_description = Column(String(500))
    suggested_h1 = Column(String(200))
    suggested_publish_date = Column(String(20))
    target_url = Column(String(500))

    status = Column(String(20), default="pending")
    completed_at = Column(DateTime(timezone=True))

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    analysis = relationship("AITodoAnalysis", back_populates="todos")