"""
Authentication middleware for API key validation
"""
from fastapi import HTTPException, status
from fastapi.security import APIKeyHeader
from app.config import settings
from app.utils import logger


# API Key header dependency
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


async def verify_api_key(api_key: str = None) -> str:
    """
    Verify API key from request header
    
    Args:
        api_key: API key from X-API-Key header
        
    Returns:
        str: Validated API key
        
    Raises:
        HTTPException: If API key is missing or invalid
    """
    logger.debug(f"Verifying API key: {api_key[:10] if api_key else 'None'}...")
    
    if not api_key:
        logger.warning("API key is missing in request")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API Key is missing. Please provide X-API-Key header."
        )
    
    if api_key not in settings.api_keys_list:
        logger.warning(f"Invalid API key attempted: {api_key[:10]}...")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API Key"
        )
    
    logger.debug("API key verified successfully")
    return api_key

