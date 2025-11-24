"""
Content management API routes
Endpoints for creating, retrieving, publishing, and rolling back content
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.middleware import verify_api_key, api_key_header
from app.schemas import (
    ContentCreateRequest,
    ContentPublishRequest,
    ContentRollbackRequest,
    ContentVersionResponse,
    ContentResponse,
    ErrorResponse
)
from app.services import ContentService
from app.utils import logger


router = APIRouter(prefix="/content", tags=["Content Management"])


@router.post(
    "/{site_id}",
    response_model=ContentVersionResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        401: {"model": ErrorResponse, "description": "Unauthorized - Invalid or missing API key"},
        404: {"model": ErrorResponse, "description": "Site not found"},
        422: {"model": ErrorResponse, "description": "Validation error"}
    }
)
async def create_or_update_content(
    site_id: int,
    request: ContentCreateRequest,
    db: AsyncSession = Depends(get_db),
    api_key: str = Depends(api_key_header)
):
    """
    Create or update content for a site (creates new draft version)
    
    - **Requires authentication**: Valid API key in X-API-Key header
    - **Creates new draft version** with incremented version_number
    - **Content blocks**: hero, gallery, about (all mandatory)
    
    **Example request body:**
    ```json
    {
        "content": {
            "hero": {
                "title": "Welcome to My Store",
                "subtitle": "Discover amazing products",
                "image_url": "https://example.com/hero.jpg"
            },
            "gallery": {
                "images": [
                    {"image_url": "https://example.com/img1.jpg", "caption": "Product 1"},
                    {"image_url": "https://example.com/img2.jpg", "caption": "Product 2"}
                ]
            },
            "about": {
                "type": "general",
                "description": "We are a creative studio...",
                "image_url": "https://example.com/about.jpg"
            }
        }
    }
    ```
    """
    await verify_api_key(api_key)
    logger.info(f"POST /content/{site_id} - Creating new draft content")
    
    # Convert Pydantic model to dict for service layer
    content_dict = request.content.model_dump()
    
    # Create new draft version
    new_version = await ContentService.create_or_update_content(
        site_id=site_id,
        content=content_dict,
        db=db
    )
    
    logger.info(f"Successfully created draft version {new_version.version_number} for site_id={site_id}")
    return new_version


@router.get(
    "/{site_id}",
    response_model=ContentResponse,
    responses={
        404: {"model": ErrorResponse, "description": "No published content found"}
    }
)
async def get_published_content(
    site_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Retrieve published content for a site
    
    - **No authentication required** (public endpoint)
    - Returns latest published version
    - Returns 404 if no published content exists
    """
    logger.info(f"GET /content/{site_id} - Retrieving published content")
    
    published_version = await ContentService.get_published_content(
        site_id=site_id,
        db=db
    )
    
    if not published_version:
        logger.warning(f"No published content found for site_id={site_id}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No published content found for site {site_id}"
        )
    
    logger.info(f"Successfully retrieved published version {published_version.version_number} for site_id={site_id}")
    return published_version


@router.post(
    "/{site_id}/publish",
    response_model=ContentVersionResponse,
    responses={
        401: {"model": ErrorResponse, "description": "Unauthorized - Invalid or missing API key"},
        404: {"model": ErrorResponse, "description": "Draft version not found"},
        400: {"model": ErrorResponse, "description": "Version is not a draft"}
    }
)
async def publish_draft(
    site_id: int,
    request: ContentPublishRequest,
    db: AsyncSession = Depends(get_db),
    api_key: str = Depends(api_key_header)
):
    """
    Publish a draft version (mark it live)
    
    - **Requires authentication**: Valid API key in X-API-Key header
    - Archives previous published versions
    - Sets published_at timestamp
    - If version_number not provided, publishes latest draft
    
    **Example request body:**
    ```json
    {
        "version_number": 3
    }
    ```
    Or empty body to publish latest draft:
    ```json
    {}
    ```
    """
    await verify_api_key(api_key)
    logger.info(f"POST /content/{site_id}/publish - Publishing draft version={request.version_number}")
    
    published_version = await ContentService.publish_draft(
        site_id=site_id,
        version_number=request.version_number,
        db=db
    )
    
    logger.info(f"Successfully published version {published_version.version_number} for site_id={site_id}")
    return published_version


@router.post(
    "/{site_id}/rollback",
    response_model=ContentVersionResponse,
    responses={
        401: {"model": ErrorResponse, "description": "Unauthorized - Invalid or missing API key"},
        404: {"model": ErrorResponse, "description": "Source version not found"}
    }
)
async def rollback_version(
    site_id: int,
    request: ContentRollbackRequest,
    db: AsyncSession = Depends(get_db),
    api_key: str = Depends(api_key_header)
):
    """
    Rollback to a previous version

    - **Requires authentication**: Valid API key in X-API-Key header
    - Creates new draft version from specified source version
    - Sets created_by='rollback' and source_version_number
    - New version will be in draft status

    **Example request body:**
    ```json
    {
        "source_version_number": 2
    }
    ```
    """
    await verify_api_key(api_key)
    logger.info(f"POST /content/{site_id}/rollback - Rolling back to version {request.source_version_number}")

    new_version = await ContentService.rollback_version(
        site_id=site_id,
        source_version_number=request.source_version_number,
        db=db
    )

    logger.info(f"Successfully rolled back to version {request.source_version_number}, created new version {new_version.version_number} for site_id={site_id}")
    return new_version

