from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

class IssueType(Base):
    __tablename__ = "issue_types"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(50), unique=True, nullable=False)
    category = Column(String(50), nullable=False)
    name = Column(String(200), nullable=False)
    description = Column(Text)
    severity = Column(String(20), nullable=False)
    auto_fixable = Column(Boolean, default=False)
    fix_suggestion = Column(Text)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    issues = relationship("Issue", back_populates="issue_type")