"""
Content version model for versioned content management
"""
from sqlalchemy import Column, Integer, String, DateTime, JSON, ForeignKey, Enum, Index, UniqueConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database.base import Base
import enum


class CreatedByEnum(str, enum.Enum):
    """
    Enum for tracking how a content version was created
    
    Values:
        INITIAL: First version created for a site
        EDIT: Version created by editing existing content
        ROLLBACK: Version created by rolling back to a previous version
    """
    INITIAL = "initial"
    EDIT = "edit"
    ROLLBACK = "rollback"


class ContentVersion(Base):
    """
    Content version model for storing versioned content with draft/publish workflow
    
    Attributes:
        id: Primary key
        site_id: Foreign key to sites table
        version_number: Sequential version number for the site
        status: Current status (draft, published, archived)
        content: JSON content containing hero, gallery, about blocks
        created_at: Timestamp when version was created
        published_at: Timestamp when version was published (nullable)
        created_by: How this version was created (initial, edit, rollback)
        source_version_number: Reference to source version for rollbacks (nullable)
        
    Relationships:
        site: Back reference to Site model
        
    Constraints:
        - Foreign key: site_id references sites.id
        - Unique constraint: (site_id, version_number) must be unique
        - Index: (site_id, status, version_number) for efficient queries
    """
    __tablename__ = "content_versions"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    site_id = Column(
        Integer,
        ForeignKey("sites.id", name="fk_content_site"),
        nullable=False
    )
    version_number = Column(Integer, nullable=False)
    status = Column(String(50), nullable=False, default="draft")
    content = Column(JSON, nullable=False)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    published_at = Column(DateTime, nullable=True)
    created_by = Column(
        Enum(CreatedByEnum, values_callable=lambda obj: [e.value for e in obj]),
        nullable=False,
        default=CreatedByEnum.INITIAL
    )
    source_version_number = Column(Integer, nullable=True)

    # Relationship to site
    site = relationship("Site", back_populates="content_versions")

    # Constraints and indexes
    __table_args__ = (
        UniqueConstraint("site_id", "version_number", name="uq_site_version"),
        Index(
            "idx_site_status_version",
            "site_id",
            "status",
            "version_number"
        ),
    )

    def __repr__(self):
        return f"<ContentVersion(id={self.id}, site_id={self.site_id}, version={self.version_number}, status='{self.status}')>"

