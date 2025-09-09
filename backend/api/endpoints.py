"""API endpoints for music recognition and management."""

import io
import uuid
import time
import logging
from typing import List, Optional
from fastapi import APIRouter, UploadFile, File, HTTPException, Form, Depends, Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import numpy as np

from dsp import load_audio_file, validate_audio_format
from fingerprinting import create_fingerprint, analyze_hash_distribution
from matching import recognize_song, MatchResult, get_recognition_stats
from database import (
    get_redis_index, get_metadata_manager,
    SongMetadataCreate, SongMetadataUpdate, SongMetadata
)
from utils.config import settings

logger = logging.getLogger(__name__)
router = APIRouter()


# Pydantic models for API responses
class RecognitionResponse(BaseModel):
    """Response model for recognition endpoint."""
    success: bool
    match: Optional[dict] = None
    processing_time: float
    query_info: dict


class IndexingResponse(BaseModel):
    """Response model for indexing endpoint."""
    success: bool
    song_id: str
    message: str
    hash_count: int
    processing_time: float


class StatsResponse(BaseModel):
    """Response model for stats endpoint."""
    index_stats: dict
    database_stats: dict
    system_ready: bool


# Helper functions
def validate_audio_file(file: UploadFile) -> None:
    """Validate uploaded audio file."""
    # Check file size
    if hasattr(file, 'size') and file.size > settings.MAX_UPLOAD_SIZE:
        raise HTTPException(
            status_code=413,
            detail=f"File too large. Maximum size: {settings.MAX_UPLOAD_SIZE / (1024*1024):.1f}MB"
        )
    
    # Check file type
    allowed_types = [
        "audio/wav", "audio/wave", "audio/x-wav",
        "audio/mpeg", "audio/mp3",
        "audio/flac", "audio/x-flac",
        "audio/ogg", "audio/vorbis"
    ]
    
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=415,
            detail=f"Unsupported file type: {file.content_type}. "
                   f"Supported types: {', '.join(allowed_types)}"
        )


async def load_audio_from_upload(file: UploadFile) -> tuple[np.ndarray, int]:
    """Load audio from uploaded file."""
    try:
        # Read file content
        content = await file.read()
        audio_io = io.BytesIO(content)
        
        # Load audio
        audio, sr = load_audio_file(
            audio_io,
            target_sample_rate=settings.SAMPLE_RATE,
            duration=settings.MAX_AUDIO_DURATION
        )
        
        # Validate audio
        validate_audio_format(audio, sr, settings.MAX_AUDIO_DURATION)
        
        return audio, sr
        
    except Exception as e:
        logger.error(f"Failed to load audio from upload: {e}")
        raise HTTPException(status_code=400, detail=f"Invalid audio file: {str(e)}")


# API Endpoints
@router.post("/recognize", response_model=RecognitionResponse)
async def recognize_audio(
    file: UploadFile = File(..., description="Audio file to recognize (WAV, MP3, FLAC, OGG)")
):
    """
    Recognize a song from an audio file.
    
    Upload an audio file (max 30 seconds) and get back song information
    if a match is found in the database.
    """
    start_time = time.time()
    
    try:
        # Validate file
        validate_audio_file(file)
        
        # Load audio
        audio, sample_rate = await load_audio_from_upload(file)
        
        # Create fingerprint
        hashes = create_fingerprint(audio, sample_rate)
        
        if not hashes:
            return RecognitionResponse(
                success=False,
                processing_time=time.time() - start_time,
                query_info={
                    "duration": len(audio) / sample_rate,
                    "sample_rate": sample_rate,
                    "hash_count": 0
                }
            )
        
        # Recognize song
        result = recognize_song(hashes)
        
        processing_time = time.time() - start_time
        
        # Prepare response
        query_info = {
            "duration": len(audio) / sample_rate,
            "sample_rate": sample_rate,
            "hash_count": len(hashes),
            "file_size": len(await file.read()) if hasattr(file, 'read') else 0
        }
        
        if result:
            match_data = {
                "song_id": result.song_id,
                "title": result.title,
                "artist": result.artist,
                "confidence": result.confidence,
                "offset": result.offset,
                "matches": result.matches
            }
            
            return RecognitionResponse(
                success=True,
                match=match_data,
                processing_time=processing_time,
                query_info=query_info
            )
        else:
            return RecognitionResponse(
                success=False,
                processing_time=processing_time,
                query_info=query_info
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Recognition failed: {e}")
        raise HTTPException(status_code=500, detail="Recognition failed")


@router.post("/index", response_model=IndexingResponse)
async def index_song(
    file: UploadFile = File(..., description="Audio file to index"),
    title: str = Form(..., description="Song title"),
    artist: str = Form(..., description="Artist name"),
    album: Optional[str] = Form(None, description="Album name"),
    genre: Optional[str] = Form(None, description="Genre"),
    year: Optional[int] = Form(None, description="Release year")
):
    """
    Index a new song in the database.
    
    Upload an audio file along with metadata to add it to the recognition database.
    This endpoint is typically used by administrators to build the song database.
    """
    start_time = time.time()
    
    try:
        # Validate file
        validate_audio_file(file)
        
        # Load audio
        audio, sample_rate = await load_audio_from_upload(file)
        
        # Generate unique song ID
        song_id = str(uuid.uuid4())
        
        # Create fingerprint
        hashes = create_fingerprint(audio, sample_rate)
        
        if not hashes:
            raise HTTPException(status_code=400, detail="Could not generate fingerprint from audio")
        
        # Prepare metadata
        metadata = SongMetadataCreate(
            id=song_id,
            title=title,
            artist=artist,
            album=album,
            genre=genre,
            year=year,
            duration=len(audio) / sample_rate,
            sample_rate=sample_rate,
            hash_count=len(hashes)
        )
        
        # Store in database
        metadata_manager = get_metadata_manager()
        song_record = metadata_manager.create_song(metadata)
        
        if not song_record:
            raise HTTPException(status_code=500, detail="Failed to create song record")
        
        # Index hashes
        redis_index = get_redis_index()
        success = redis_index.index_song(
            song_id,
            hashes,
            metadata={"title": title, "artist": artist, "album": album or ""}
        )
        
        if not success:
            # Cleanup: remove song record if indexing failed
            metadata_manager.delete_song(song_id)
            raise HTTPException(status_code=500, detail="Failed to index song hashes")
        
        # Mark as indexed
        metadata_manager.update_song(
            song_id,
            SongMetadataUpdate(indexed=True)
        )
        
        processing_time = time.time() - start_time
        
        return IndexingResponse(
            success=True,
            song_id=song_id,
            message=f"Successfully indexed '{title}' by {artist}",
            hash_count=len(hashes),
            processing_time=processing_time
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Indexing failed: {e}")
        raise HTTPException(status_code=500, detail="Indexing failed")


@router.get("/songs", response_model=List[dict])
async def list_songs(
    query: Optional[str] = Query(None, description="Search query"),
    artist: Optional[str] = Query(None, description="Filter by artist"),
    album: Optional[str] = Query(None, description="Filter by album"),
    genre: Optional[str] = Query(None, description="Filter by genre"),
    indexed_only: bool = Query(True, description="Show only indexed songs"),
    limit: int = Query(100, description="Maximum results"),
    offset: int = Query(0, description="Results offset")
):
    """
    List songs in the database with optional filtering.
    
    Returns a list of songs with their metadata. Supports text search
    and filtering by various attributes.
    """
    try:
        metadata_manager = get_metadata_manager()
        
        if query or artist or album or genre:
            songs = metadata_manager.search_songs(
                query=query,
                artist=artist,
                album=album,
                genre=genre,
                limit=limit,
                offset=offset
            )
        else:
            songs = metadata_manager.get_all_songs(indexed_only=indexed_only)
            # Apply pagination manually for get_all_songs
            songs = songs[offset:offset + limit]
        
        # Convert to dictionaries
        song_list = [song.to_dict() for song in songs]
        
        return song_list
    
    except Exception as e:
        logger.error(f"Failed to list songs: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve songs")


@router.get("/songs/{song_id}")
async def get_song(song_id: str):
    """Get detailed information about a specific song."""
    try:
        metadata_manager = get_metadata_manager()
        song = metadata_manager.get_song(song_id)
        
        if not song:
            raise HTTPException(status_code=404, detail="Song not found")
        
        return song.to_dict()
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get song {song_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve song")


@router.delete("/songs/{song_id}")
async def delete_song(song_id: str):
    """Delete a song from the database and index."""
    try:
        metadata_manager = get_metadata_manager()
        redis_index = get_redis_index()
        
        # Check if song exists
        song = metadata_manager.get_song(song_id)
        if not song:
            raise HTTPException(status_code=404, detail="Song not found")
        
        # Remove from Redis index
        redis_success = redis_index.delete_song(song_id)
        
        # Remove from metadata database
        db_success = metadata_manager.delete_song(song_id)
        
        if not (redis_success and db_success):
            logger.warning(f"Partial deletion of song {song_id}: Redis={redis_success}, DB={db_success}")
        
        return {
            "success": True,
            "message": f"Deleted song: {song.title} by {song.artist}",
            "song_id": song_id
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to delete song {song_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to delete song")


@router.get("/stats", response_model=StatsResponse)
async def get_stats():
    """Get system statistics and status."""
    try:
        stats = get_recognition_stats()
        
        return StatsResponse(
            index_stats=stats.get("index_stats", {}),
            database_stats=stats.get("database_stats", {}),
            system_ready=stats.get("system_ready", False)
        )
    
    except Exception as e:
        logger.error(f"Failed to get stats: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve statistics")


@router.post("/admin/optimize")
async def optimize_index():
    """Optimize the hash index by removing empty entries."""
    try:
        redis_index = get_redis_index()
        success = redis_index.optimize_index()
        
        if success:
            return {"success": True, "message": "Index optimization completed"}
        else:
            raise HTTPException(status_code=500, detail="Index optimization failed")
    
    except Exception as e:
        logger.error(f"Index optimization failed: {e}")
        raise HTTPException(status_code=500, detail="Index optimization failed")


@router.post("/admin/clear")
async def clear_index():
    """Clear the entire index (use with extreme caution)."""
    try:
        redis_index = get_redis_index()
        success = redis_index.clear_index()
        
        if success:
            return {"success": True, "message": "Index cleared successfully"}
        else:
            raise HTTPException(status_code=500, detail="Failed to clear index")
    
    except Exception as e:
        logger.error(f"Index clearing failed: {e}")
        raise HTTPException(status_code=500, detail="Failed to clear index")
