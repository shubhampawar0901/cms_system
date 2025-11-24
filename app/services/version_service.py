"""
Version management service
Helper functions for version number management and queries
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, update
from app.models import ContentVersion
from app.utils import logger
from typing import Optional


class VersionService:
    """Helper service for version management"""
    
    @staticmethod
    async def get_next_version_number(site_id: int, db: AsyncSession) -> int:
        """
        Get next version number for a site
        
        Args:
            site_id: Site ID
            db: Database session
            
        Returns:
            int: Next version number (max + 1, or 1 if no versions exist)
        """
        logger.debug(f"Getting next version number for site_id={site_id}")
        
        # Query max version_number for site_id
        result = await db.execute(
            select(func.max(ContentVersion.version_number))
            .where(ContentVersion.site_id == site_id)
        )
        max_version = result.scalar()
        
        next_version = (max_version or 0) + 1
        logger.debug(f"Next version number for site_id={site_id}: {next_version}")
        
        return next_version
    
    @staticmethod
    async def get_version_by_number(
        site_id: int,
        version_number: int,
        db: AsyncSession
    ) -> Optional[ContentVersion]:
        """
        Get specific version by site_id and version_number
        
        Args:
            site_id: Site ID
            version_number: Version number
            db: Database session
            
        Returns:
            ContentVersion or None if not found
        """
        logger.debug(f"Getting version {version_number} for site_id={site_id}")
        
        result = await db.execute(
            select(ContentVersion)
            .where(
                ContentVersion.site_id == site_id,
                ContentVersion.version_number == version_number
            )
        )
        version = result.scalar_one_or_none()
        
        if version:
            logger.debug(f"Found version {version_number} for site_id={site_id}")
        else:
            logger.warning(f"Version {version_number} not found for site_id={site_id}")
        
        return version
    
    @staticmethod
    async def archive_published_versions(site_id: int, db: AsyncSession) -> int:
        """
        Archive all published versions for a site
        
        Args:
            site_id: Site ID
            db: Database session
            
        Returns:
            int: Number of versions archived
        """
        logger.debug(f"Archiving published versions for site_id={site_id}")
        
        # Update all published versions to archived
        result = await db.execute(
            update(ContentVersion)
            .where(
                ContentVersion.site_id == site_id,
                ContentVersion.status == "published"
            )
            .values(status="archived")
        )
        
        archived_count = result.rowcount
        logger.info(f"Archived {archived_count} published versions for site_id={site_id}")
        
        return archived_count

