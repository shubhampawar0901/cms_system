"""
API Routes Package

Exports:
    content_router: Content management endpoints
    site_router: Site management endpoints
"""
from app.routes.content import router as content_router
from app.routes.site import router as site_router

__all__ = ["content_router", "site_router"]

