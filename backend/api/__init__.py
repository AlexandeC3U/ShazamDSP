"""API module for web endpoints."""

from .server import create_app, app
from .endpoints import router

__all__ = ["create_app", "app", "router"]
