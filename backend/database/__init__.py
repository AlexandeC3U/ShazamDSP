"""Database module for hash storage and retrieval."""

from .redis_index import RedisIndex, get_redis_index
from .metadata import (
    SongMetadata, MetadataManager, SongMetadataCreate, SongMetadataUpdate,
    get_metadata_manager, init_database
)

__all__ = [
    "RedisIndex", "get_redis_index",
    "SongMetadata", "MetadataManager", "SongMetadataCreate", "SongMetadataUpdate",
    "get_metadata_manager", "init_database"
]
