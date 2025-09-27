from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text, ARRAY, Float, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

class Page(Base):
    __tablename__ = "pages"

    id = Column(Integer, primary_key=True, index=True)
    crawl_id = Column(Integer, ForeignKey("crawls.id", ondelete="CASCADE"), nullable=False)
    url = Column(Text, nullable=False)
    title = Column(String(500))
    meta_description = Column(Text)
    h1_tags = Column(ARRAY(Text))
    canonical_url = Column(Text)
    has_schema_markup = Column(Boolean, default=False)
    schema_types = Column(ARRAY(Text))
    load_time_ms = Column(Integer)
    page_size_kb = Column(Integer)
    is_mobile_friendly = Column(Boolean)
    has_viewport_meta = Column(Boolean, default=False)
    total_images = Column(Integer, default=0)
    images_without_alt = Column(Integer, default=0)
    internal_links = Column(Integer, default=0)
    external_links = Column(Integer, default=0)
    broken_links = Column(Integer, default=0)
    status_code = Column(Integer)
    redirect_chain = Column(ARRAY(Text))
    word_count = Column(Integer)
    lang = Column(String(10))
    seo_score = Column(Float)
    keywords = Column(ARRAY(Text))
    estimated_traffic = Column(Integer)
    action_items = Column(JSON)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    crawl = relationship("Crawl", back_populates="pages")
    issues = relationship("Issue", back_populates="page", cascade="all, delete-orphan")