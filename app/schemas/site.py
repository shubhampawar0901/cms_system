"""
Pydantic schemas for site management
"""
from pydantic import BaseModel, Field
from datetime import datetime


class SiteCreate(BaseModel):
    """
    Request schema for creating a new site
    
    Attributes:
        name: Site name (min 2 characters)
    """
    name: str = Field(..., min_length=2, max_length=255, description="Site name (min 2 characters)")


class SiteResponse(BaseModel):
    """
    Response schema for site
    
    Attributes:
        id: Site ID
        name: Site name
        created_at: Creation timestamp
    """
    id: int
    name: str
    created_at: datetime

    class Config:
        from_attributes = True

