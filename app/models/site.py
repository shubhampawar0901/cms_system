"""
Site model for creator storefronts
"""
from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database.base import Base


class Site(Base):
    """
    Site model representing creator storefronts
    
    Attributes:
        id: Primary key
        name: Site name (min 2 characters)
        created_at: Timestamp when site was created
        content_versions: Relationship to all content versions for this site
    """
    __tablename__ = "sites"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(255), nullable=False)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)

    # Relationship to content versions
    content_versions = relationship(
        "ContentVersion",
        back_populates="site",
        cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<Site(id={self.id}, name='{self.name}')>"

