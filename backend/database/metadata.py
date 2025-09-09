"""Song metadata management using SQLAlchemy."""

import logging
from typing import Optional, List, Dict, Any
from datetime import datetime
from sqlalchemy import create_engine, Column, String, DateTime, Integer, Float, Text, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.exc import SQLAlchemyError
from pydantic import BaseModel
from utils.config import settings, get_database_url

logger = logging.getLogger(__name__)

# SQLAlchemy setup
Base = declarative_base()
engine = None
SessionLocal = None


class SongMetadata(Base):
    """SQLAlchemy model for song metadata."""
    
    __tablename__ = "songs"
    
    id = Column(String, primary_key=True, index=True)
    title = Column(String, nullable=False)
    artist = Column(String, nullable=False)
    album = Column(String)
    genre = Column(String)
    year = Column(Integer)
    duration = Column(Float)  # Duration in seconds
    file_path = Column(String)
    file_size = Column(Integer)  # Size in bytes
    sample_rate = Column(Integer)
    bit_rate = Column(Integer)
    hash_count = Column(Integer, default=0)  # Number of fingerprint hashes
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    indexed = Column(Boolean, default=False)
    notes = Column(Text)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "id": self.id,
            "title": self.title,
            "artist": self.artist,
            "album": self.album,
            "genre": self.genre,
            "year": self.year,
            "duration": self.duration,
            "file_path": self.file_path,
            "file_size": self.file_size,
            "sample_rate": self.sample_rate,
            "bit_rate": self.bit_rate,
            "hash_count": self.hash_count,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "indexed": self.indexed,
            "notes": self.notes
        }


class SongMetadataCreate(BaseModel):
    """Pydantic model for creating song metadata."""
    
    id: str
    title: str
    artist: str
    album: Optional[str] = None
    genre: Optional[str] = None
    year: Optional[int] = None
    duration: Optional[float] = None
    file_path: Optional[str] = None
    file_size: Optional[int] = None
    sample_rate: Optional[int] = None
    bit_rate: Optional[int] = None
    notes: Optional[str] = None


class SongMetadataUpdate(BaseModel):
    """Pydantic model for updating song metadata."""
    
    title: Optional[str] = None
    artist: Optional[str] = None
    album: Optional[str] = None
    genre: Optional[str] = None
    year: Optional[int] = None
    duration: Optional[float] = None
    file_path: Optional[str] = None
    file_size: Optional[int] = None
    sample_rate: Optional[int] = None
    bit_rate: Optional[int] = None
    hash_count: Optional[int] = None
    indexed: Optional[bool] = None
    notes: Optional[str] = None


def init_database():
    """Initialize database connection and create tables."""
    global engine, SessionLocal
    
    try:
        database_url = get_database_url()
        engine = create_engine(
            database_url,
            pool_size=10,
            max_overflow=20,
            pool_pre_ping=True,
            echo=settings.LOG_LEVEL == "DEBUG"
        )
        
        SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
        
        # Create tables
        Base.metadata.create_all(bind=engine)
        
        logger.info("Database initialized successfully")
        
    except Exception as e:
        logger.error(f"Failed to initialize database: {e}")
        raise


def get_db_session() -> Session:
    """Get database session."""
    if SessionLocal is None:
        init_database()
    return SessionLocal()


class MetadataManager:
    """Manager for song metadata operations."""
    
    def __init__(self):
        """Initialize metadata manager."""
        if engine is None:
            init_database()
    
    def create_song(self, song_data: SongMetadataCreate) -> Optional[SongMetadata]:
        """
        Create a new song record.
        
        Args:
            song_data: Song metadata
            
        Returns:
            Created SongMetadata object or None if failed
        """
        try:
            with get_db_session() as db:
                # Check if song already exists
                existing = db.query(SongMetadata).filter(SongMetadata.id == song_data.id).first()
                if existing:
                    logger.warning(f"Song with ID {song_data.id} already exists")
                    return None
                
                # Create new song
                song = SongMetadata(**song_data.dict())
                db.add(song)
                db.commit()
                db.refresh(song)
                
                logger.info(f"Created song record: {song_data.id}")
                return song
                
        except SQLAlchemyError as e:
            logger.error(f"Failed to create song {song_data.id}: {e}")
            return None
    
    def get_song(self, song_id: str) -> Optional[SongMetadata]:
        """
        Get song by ID.
        
        Args:
            song_id: Song identifier
            
        Returns:
            SongMetadata object or None if not found
        """
        try:
            with get_db_session() as db:
                song = db.query(SongMetadata).filter(SongMetadata.id == song_id).first()
                return song
                
        except SQLAlchemyError as e:
            logger.error(f"Failed to get song {song_id}: {e}")
            return None
    
    def update_song(self, song_id: str, update_data: SongMetadataUpdate) -> Optional[SongMetadata]:
        """
        Update song metadata.
        
        Args:
            song_id: Song identifier
            update_data: Updated metadata
            
        Returns:
            Updated SongMetadata object or None if failed
        """
        try:
            with get_db_session() as db:
                song = db.query(SongMetadata).filter(SongMetadata.id == song_id).first()
                if not song:
                    logger.warning(f"Song {song_id} not found for update")
                    return None
                
                # Update fields
                update_dict = update_data.dict(exclude_unset=True)
                for field, value in update_dict.items():
                    setattr(song, field, value)
                
                song.updated_at = datetime.utcnow()
                db.commit()
                db.refresh(song)
                
                logger.info(f"Updated song record: {song_id}")
                return song
                
        except SQLAlchemyError as e:
            logger.error(f"Failed to update song {song_id}: {e}")
            return None
    
    def delete_song(self, song_id: str) -> bool:
        """
        Delete song record.
        
        Args:
            song_id: Song identifier
            
        Returns:
            True if successful
        """
        try:
            with get_db_session() as db:
                song = db.query(SongMetadata).filter(SongMetadata.id == song_id).first()
                if not song:
                    logger.warning(f"Song {song_id} not found for deletion")
                    return False
                
                db.delete(song)
                db.commit()
                
                logger.info(f"Deleted song record: {song_id}")
                return True
                
        except SQLAlchemyError as e:
            logger.error(f"Failed to delete song {song_id}: {e}")
            return False
    
    def search_songs(
        self,
        query: str = None,
        artist: str = None,
        album: str = None,
        genre: str = None,
        limit: int = 100,
        offset: int = 0
    ) -> List[SongMetadata]:
        """
        Search for songs with filters.
        
        Args:
            query: Text search query (searches title and artist)
            artist: Filter by artist
            album: Filter by album
            genre: Filter by genre
            limit: Maximum results to return
            offset: Number of results to skip
            
        Returns:
            List of SongMetadata objects
        """
        try:
            with get_db_session() as db:
                query_obj = db.query(SongMetadata)
                
                # Apply filters
                if query:
                    search_term = f"%{query}%"
                    query_obj = query_obj.filter(
                        (SongMetadata.title.ilike(search_term)) |
                        (SongMetadata.artist.ilike(search_term))
                    )
                
                if artist:
                    query_obj = query_obj.filter(SongMetadata.artist.ilike(f"%{artist}%"))
                
                if album:
                    query_obj = query_obj.filter(SongMetadata.album.ilike(f"%{album}%"))
                
                if genre:
                    query_obj = query_obj.filter(SongMetadata.genre.ilike(f"%{genre}%"))
                
                # Apply pagination and ordering
                songs = query_obj.order_by(SongMetadata.artist, SongMetadata.title)\
                              .offset(offset)\
                              .limit(limit)\
                              .all()
                
                return songs
                
        except SQLAlchemyError as e:
            logger.error(f"Failed to search songs: {e}")
            return []
    
    def get_all_songs(self, indexed_only: bool = False) -> List[SongMetadata]:
        """
        Get all songs.
        
        Args:
            indexed_only: Return only indexed songs
            
        Returns:
            List of all SongMetadata objects
        """
        try:
            with get_db_session() as db:
                query_obj = db.query(SongMetadata)
                
                if indexed_only:
                    query_obj = query_obj.filter(SongMetadata.indexed == True)
                
                songs = query_obj.order_by(SongMetadata.artist, SongMetadata.title).all()
                return songs
                
        except SQLAlchemyError as e:
            logger.error(f"Failed to get all songs: {e}")
            return []
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Get database statistics.
        
        Returns:
            Dictionary with statistics
        """
        try:
            with get_db_session() as db:
                total_songs = db.query(SongMetadata).count()
                indexed_songs = db.query(SongMetadata).filter(SongMetadata.indexed == True).count()
                total_hashes = db.query(SongMetadata).with_entities(
                    db.func.sum(SongMetadata.hash_count)
                ).scalar() or 0
                
                # Get most common artists
                top_artists = db.query(
                    SongMetadata.artist,
                    db.func.count(SongMetadata.id).label('count')
                ).group_by(SongMetadata.artist)\
                 .order_by(db.func.count(SongMetadata.id).desc())\
                 .limit(10).all()
                
                return {
                    "total_songs": total_songs,
                    "indexed_songs": indexed_songs,
                    "total_hashes": int(total_hashes),
                    "top_artists": [(artist, count) for artist, count in top_artists]
                }
                
        except SQLAlchemyError as e:
            logger.error(f"Failed to get stats: {e}")
            return {}


# Global metadata manager instance
_metadata_manager = None


def get_metadata_manager() -> MetadataManager:
    """Get or create global metadata manager instance."""
    global _metadata_manager
    if _metadata_manager is None:
        _metadata_manager = MetadataManager()
    return _metadata_manager
