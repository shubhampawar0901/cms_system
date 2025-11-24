"""
Pydantic schemas for content management API
"""
from pydantic import BaseModel, Field, field_validator
from datetime import datetime
from typing import Optional, List, Dict, Any


# ===== Content Block Schemas =====

class HeroBlock(BaseModel):
    """
    Hero section schema
    
    Attributes:
        title: Hero title (mandatory)
        subtitle: Hero subtitle (optional)
        image_url: Hero image URL (optional)
    """
    title: str = Field(..., min_length=1, description="Hero title (mandatory)")
    subtitle: Optional[str] = Field(None, description="Hero subtitle")
    image_url: Optional[str] = Field(None, description="Hero image URL")


class GalleryItem(BaseModel):
    """
    Individual gallery item
    
    Attributes:
        image_url: Image URL (mandatory)
        caption: Image caption (optional)
    """
    image_url: str = Field(..., description="Image URL (mandatory)")
    caption: Optional[str] = Field(None, description="Image caption")


class GalleryBlock(BaseModel):
    """
    Gallery section schema
    
    Attributes:
        images: List of gallery images (at least 1 required)
    """
    images: List[GalleryItem] = Field(..., min_length=1, description="List of gallery images")


class ContentBlocks(BaseModel):
    """
    Content blocks structure - all blocks are mandatory
    
    Attributes:
        hero: Hero section
        gallery: Gallery section
        about: About section (flexible structure)
    """
    hero: HeroBlock = Field(..., description="Hero section")
    gallery: GalleryBlock = Field(..., description="Gallery section")
    about: Dict[str, Any] = Field(..., description="About section (flexible structure)")


# ===== Request Schemas =====

class ContentCreateRequest(BaseModel):
    """
    Request schema for POST /content/:site_id
    
    Attributes:
        content: Content blocks (hero, gallery, about)
    """
    content: ContentBlocks = Field(..., description="Content blocks")


class ContentPublishRequest(BaseModel):
    """
    Request schema for POST /content/:site_id/publish
    
    Attributes:
        version_number: Specific version to publish (optional, defaults to latest draft)
    """
    version_number: Optional[int] = Field(
        None, 
        gt=0, 
        description="Specific version to publish (if not provided, publishes latest draft)"
    )


class ContentRollbackRequest(BaseModel):
    """
    Request schema for POST /content/:site_id/rollback
    
    Attributes:
        source_version_number: Version number to rollback to
    """
    source_version_number: int = Field(..., gt=0, description="Version number to rollback to")


# ===== Response Schemas =====

class ContentVersionResponse(BaseModel):
    """
    Detailed response with version metadata
    
    Attributes:
        id: Version ID
        site_id: Site ID
        version_number: Version number
        status: Version status (draft, published, archived)
        content: Content blocks as dictionary
        created_at: Creation timestamp
        published_at: Publication timestamp (nullable)
        created_by: How version was created (initial, edit, rollback)
        source_version_number: Source version for rollbacks (nullable)
    """
    id: int
    site_id: int
    version_number: int
    status: str
    content: Dict[str, Any]
    created_at: datetime
    published_at: Optional[datetime]
    created_by: str
    source_version_number: Optional[int]

    class Config:
        from_attributes = True


class ContentResponse(BaseModel):
    """
    Simplified response for GET /content/:site_id (published content only)
    
    Attributes:
        site_id: Site ID
        version_number: Version number
        content: Content blocks as dictionary
        published_at: Publication timestamp (nullable)
    """
    site_id: int
    version_number: int
    content: Dict[str, Any]
    published_at: Optional[datetime]

    class Config:
        from_attributes = True


# ===== Error Response Schema =====

class ErrorResponse(BaseModel):
    """
    Standard error response schema
    
    Attributes:
        detail: Error message
        error_code: Optional error code for client handling
    """
    detail: str = Field(..., description="Error message")
    error_code: Optional[str] = Field(None, description="Error code for client handling")

