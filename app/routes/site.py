"""
Site management API routes
Endpoints for creating and managing sites
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.middleware import verify_api_key, api_key_header
from app.schemas import SiteCreate, SiteResponse, ErrorResponse
from app.models import Site
from app.utils import logger


router = APIRouter(prefix="/sites", tags=["Site Management"])


@router.post(
    "/",
    response_model=SiteResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        401: {"model": ErrorResponse, "description": "Unauthorized - Invalid or missing API key"},
        422: {"model": ErrorResponse, "description": "Validation error"}
    }
)
async def create_site(
    request: SiteCreate,
    db: AsyncSession = Depends(get_db),
    api_key: str = Depends(api_key_header)
):
    """
    Create a new site
    
    - **Requires authentication**: Valid API key in X-API-Key header
    - **Site name**: Minimum 2 characters
    
    **Example request body:**
    ```json
    {
        "name": "My Creator Store"
    }
    ```
    """
    await verify_api_key(api_key)
    logger.info(f"POST /sites - Creating new site: {request.name}")
    
    # Create new site
    new_site = Site(name=request.name)
    db.add(new_site)
    await db.flush()
    await db.refresh(new_site)
    
    logger.info(f"Successfully created site: id={new_site.id}, name={new_site.name}")
    return new_site


@router.get(
    "/{site_id}",
    response_model=SiteResponse,
    responses={
        404: {"model": ErrorResponse, "description": "Site not found"}
    }
)
async def get_site(
    site_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Get site details by ID
    
    - **No authentication required** (public endpoint)
    """
    logger.info(f"GET /sites/{site_id} - Retrieving site details")
    
    result = await db.execute(
        select(Site).where(Site.id == site_id)
    )
    site = result.scalar_one_or_none()
    
    if not site:
        logger.warning(f"Site not found: site_id={site_id}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Site with id {site_id} not found"
        )
    
    logger.info(f"Successfully retrieved site: id={site.id}, name={site.name}")
    return site

