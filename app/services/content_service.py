"""
Content management service
Business logic for content CRUD operations, publishing, and rollback
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from app.models import Site, ContentVersion, CreatedByEnum
from app.services.version_service import VersionService
from app.utils import logger
from fastapi import HTTPException, status
from typing import Dict, Any, Optional
from datetime import datetime, timezone


class ContentService:
    """Business logic for content management"""
    
    @staticmethod
    async def create_or_update_content(
        site_id: int,
        content: Dict[str, Any],
        db: AsyncSession
    ) -> ContentVersion:
        """
        Create new draft version for a site
        
        Args:
            site_id: Site ID
            content: Content blocks dictionary
            db: Database session
            
        Returns:
            ContentVersion: Created draft version
            
        Raises:
            HTTPException: If site doesn't exist
        """
        logger.info(f"Creating new draft content for site_id={site_id}")
        
        # Check if site exists
        result = await db.execute(
            select(Site).where(Site.id == site_id)
        )
        site = result.scalar_one_or_none()
        
        if not site:
            logger.error(f"Site not found: site_id={site_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Site with id {site_id} not found"
            )
        
        # Get next version number
        next_version = await VersionService.get_next_version_number(site_id, db)
        
        # Determine created_by based on version number
        created_by = CreatedByEnum.INITIAL if next_version == 1 else CreatedByEnum.EDIT
        
        # Create new draft version
        new_version = ContentVersion(
            site_id=site_id,
            version_number=next_version,
            status="draft",
            content=content,
            created_by=created_by,
            source_version_number=None
        )
        
        db.add(new_version)
        await db.flush()
        await db.refresh(new_version)
        
        logger.info(f"Created draft version {next_version} for site_id={site_id}, id={new_version.id}")
        
        return new_version
    
    @staticmethod
    async def get_published_content(
        site_id: int,
        db: AsyncSession
    ) -> Optional[ContentVersion]:
        """
        Get latest published content for a site
        
        Args:
            site_id: Site ID
            db: Database session
            
        Returns:
            ContentVersion or None if no published version exists
        """
        logger.debug(f"Getting published content for site_id={site_id}")
        
        # Query for published version with highest version_number
        result = await db.execute(
            select(ContentVersion)
            .where(
                ContentVersion.site_id == site_id,
                ContentVersion.status == "published"
            )
            .order_by(desc(ContentVersion.version_number))
            .limit(1)
        )
        published_version = result.scalar_one_or_none()
        
        if published_version:
            logger.info(f"Found published version {published_version.version_number} for site_id={site_id}")
        else:
            logger.warning(f"No published content found for site_id={site_id}")
        
        return published_version
    
    @staticmethod
    async def publish_draft(
        site_id: int,
        version_number: Optional[int],
        db: AsyncSession
    ) -> ContentVersion:
        """
        Publish a draft version
        
        Args:
            site_id: Site ID
            version_number: Specific version to publish (optional)
            db: Database session
            
        Returns:
            ContentVersion: Published version
            
        Raises:
            HTTPException: If version not found or not a draft
        """
        logger.info(f"Publishing draft for site_id={site_id}, version_number={version_number}")
        
        # Get version to publish
        if version_number:
            # Publish specific version
            version_to_publish = await VersionService.get_version_by_number(
                site_id, version_number, db
            )
        else:
            # Publish latest draft
            result = await db.execute(
                select(ContentVersion)
                .where(
                    ContentVersion.site_id == site_id,
                    ContentVersion.status == "draft"
                )
                .order_by(desc(ContentVersion.version_number))
                .limit(1)
            )
            version_to_publish = result.scalar_one_or_none()

        if not version_to_publish:
            logger.error(f"Draft version not found for site_id={site_id}, version_number={version_number}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Draft version not found"
            )

        if version_to_publish.status != "draft":
            logger.error(f"Version {version_to_publish.version_number} is not a draft (status={version_to_publish.status})")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Version {version_to_publish.version_number} is not a draft"
            )

        # Archive previous published versions
        await VersionService.archive_published_versions(site_id, db)

        # Update version to published
        version_to_publish.status = "published"
        version_to_publish.published_at = datetime.now(timezone.utc)

        await db.flush()
        await db.refresh(version_to_publish)

        logger.info(f"Published version {version_to_publish.version_number} for site_id={site_id}")

        return version_to_publish

    @staticmethod
    async def rollback_version(
        site_id: int,
        source_version_number: int,
        db: AsyncSession
    ) -> ContentVersion:
        """
        Rollback to a previous version

        Args:
            site_id: Site ID
            source_version_number: Version number to rollback to
            db: Database session

        Returns:
            ContentVersion: New version created from rollback

        Raises:
            HTTPException: If source version not found
        """
        logger.info(f"Rolling back site_id={site_id} to version {source_version_number}")

        # Get source version
        source_version = await VersionService.get_version_by_number(
            site_id, source_version_number, db
        )

        if not source_version:
            logger.error(f"Source version {source_version_number} not found for site_id={site_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Version {source_version_number} not found"
            )

        # Get next version number
        next_version = await VersionService.get_next_version_number(site_id, db)

        # Create new version with content from source
        new_version = ContentVersion(
            site_id=site_id,
            version_number=next_version,
            status="draft",
            content=source_version.content,
            created_by=CreatedByEnum.ROLLBACK,
            source_version_number=source_version_number
        )

        db.add(new_version)
        await db.flush()
        await db.refresh(new_version)

        logger.info(f"Created rollback version {next_version} from version {source_version_number} for site_id={site_id}")

        return new_version

