"""Command-line interface for Shazam clone management."""

import typer
import asyncio
from pathlib import Path
from typing import Optional
import logging

from dsp import load_audio_file
from fingerprinting import create_fingerprint, analyze_hash_distribution
from matching import recognize_song, get_recognition_stats
from database import (
    get_redis_index, get_metadata_manager, init_database,
    SongMetadataCreate
)
from utils.config import settings

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = typer.Typer(help="Shazam Clone Management CLI")


@app.command()
def index_file(
    file_path: Path = typer.Argument(..., help="Path to audio file"),
    title: str = typer.Option(..., help="Song title"),
    artist: str = typer.Option(..., help="Artist name"),
    album: Optional[str] = typer.Option(None, help="Album name"),
    genre: Optional[str] = typer.Option(None, help="Genre"),
    year: Optional[int] = typer.Option(None, help="Release year")
):
    """Index a single audio file."""
    try:
        if not file_path.exists():
            typer.echo(f"Error: File {file_path} does not exist", err=True)
            raise typer.Exit(1)
        
        typer.echo(f"Loading audio file: {file_path}")
        
        # Load audio
        audio, sample_rate = load_audio_file(str(file_path))
        typer.echo(f"Loaded {len(audio)/sample_rate:.2f}s of audio at {sample_rate}Hz")
        
        # Create fingerprint
        typer.echo("Generating fingerprint...")
        hashes = create_fingerprint(audio, sample_rate)
        
        if not hashes:
            typer.echo("Error: Could not generate fingerprint", err=True)
            raise typer.Exit(1)
        
        typer.echo(f"Generated {len(hashes)} hashes")
        
        # Analyze hash distribution
        stats = analyze_hash_distribution(hashes)
        typer.echo(f"Hash statistics: {stats}")
        
        # Generate song ID
        song_id = f"{artist}_{title}".replace(" ", "_").replace("/", "_")
        
        # Create metadata
        metadata = SongMetadataCreate(
            id=song_id,
            title=title,
            artist=artist,
            album=album,
            genre=genre,
            year=year,
            duration=len(audio) / sample_rate,
            file_path=str(file_path),
            sample_rate=sample_rate,
            hash_count=len(hashes)
        )
        
        # Store in database
        typer.echo("Storing metadata...")
        metadata_manager = get_metadata_manager()
        song_record = metadata_manager.create_song(metadata)
        
        if not song_record:
            typer.echo("Error: Failed to create song record", err=True)
            raise typer.Exit(1)
        
        # Index hashes
        typer.echo("Indexing hashes...")
        redis_index = get_redis_index()
        success = redis_index.index_song(
            song_id,
            hashes,
            metadata={"title": title, "artist": artist, "album": album or ""}
        )
        
        if not success:
            typer.echo("Error: Failed to index hashes", err=True)
            raise typer.Exit(1)
        
        # Mark as indexed
        from database import SongMetadataUpdate
        metadata_manager.update_song(song_id, SongMetadataUpdate(indexed=True))
        
        typer.echo(f"Successfully indexed: {artist} - {title}")
        
    except Exception as e:
        typer.echo(f"Error: {e}", err=True)
        raise typer.Exit(1)


@app.command()
def recognize_file(file_path: Path = typer.Argument(..., help="Path to audio file")):
    """Recognize a song from an audio file."""
    try:
        if not file_path.exists():
            typer.echo(f"Error: File {file_path} does not exist", err=True)
            raise typer.Exit(1)
        
        typer.echo(f"Loading audio file: {file_path}")
        
        # Load audio
        audio, sample_rate = load_audio_file(str(file_path), duration=30.0)
        typer.echo(f"Loaded {len(audio)/sample_rate:.2f}s of audio")
        
        # Create fingerprint
        typer.echo("Generating fingerprint...")
        hashes = create_fingerprint(audio, sample_rate)
        
        if not hashes:
            typer.echo("Error: Could not generate fingerprint", err=True)
            raise typer.Exit(1)
        
        typer.echo(f"Generated {len(hashes)} hashes")
        
        # Recognize song
        typer.echo("Searching for matches...")
        result = recognize_song(hashes)
        
        if result:
            typer.echo("\n🎵 Match found!")
            typer.echo(f"Title: {result.title}")
            typer.echo(f"Artist: {result.artist}")
            typer.echo(f"Confidence: {result.confidence:.3f}")
            typer.echo(f"Offset: {result.offset:.1f}s")
            typer.echo(f"Matches: {result.matches}/{result.total_query_hashes}")
            typer.echo(f"Processing time: {result.processing_time:.3f}s")
        else:
            typer.echo("❌ No matches found")
        
    except Exception as e:
        typer.echo(f"Error: {e}", err=True)
        raise typer.Exit(1)


@app.command()
def batch_index(
    directory: Path = typer.Argument(..., help="Directory containing audio files"),
    recursive: bool = typer.Option(True, help="Search recursively"),
    extensions: str = typer.Option("mp3,wav,flac,ogg", help="File extensions to process")
):
    """Index all audio files in a directory."""
    try:
        if not directory.exists():
            typer.echo(f"Error: Directory {directory} does not exist", err=True)
            raise typer.Exit(1)
        
        # Get file extensions
        ext_list = [f".{ext.strip()}" for ext in extensions.split(",")]
        
        # Find audio files
        pattern = "**/*" if recursive else "*"
        audio_files = []
        
        for ext in ext_list:
            if recursive:
                audio_files.extend(directory.rglob(f"*{ext}"))
            else:
                audio_files.extend(directory.glob(f"*{ext}"))
        
        typer.echo(f"Found {len(audio_files)} audio files")
        
        if not audio_files:
            typer.echo("No audio files found")
            return
        
        # Process each file
        success_count = 0
        
        for i, file_path in enumerate(audio_files, 1):
            typer.echo(f"\nProcessing {i}/{len(audio_files)}: {file_path.name}")
            
            try:
                # Extract metadata from filename (simple heuristic)
                stem = file_path.stem
                if " - " in stem:
                    artist, title = stem.split(" - ", 1)
                else:
                    artist = "Unknown Artist"
                    title = stem
                
                # Load and process audio
                audio, sample_rate = load_audio_file(str(file_path))
                hashes = create_fingerprint(audio, sample_rate)
                
                if not hashes:
                    typer.echo(f"  ⚠️  Skipped: Could not generate fingerprint")
                    continue
                
                # Create song record
                song_id = f"{artist}_{title}_{i}".replace(" ", "_").replace("/", "_")
                
                metadata = SongMetadataCreate(
                    id=song_id,
                    title=title,
                    artist=artist,
                    duration=len(audio) / sample_rate,
                    file_path=str(file_path),
                    sample_rate=sample_rate,
                    hash_count=len(hashes)
                )
                
                metadata_manager = get_metadata_manager()
                song_record = metadata_manager.create_song(metadata)
                
                if song_record:
                    redis_index = get_redis_index()
                    if redis_index.index_song(song_id, hashes):
                        from database import SongMetadataUpdate
                        metadata_manager.update_song(song_id, SongMetadataUpdate(indexed=True))
                        typer.echo(f"  ✅ Indexed: {artist} - {title}")
                        success_count += 1
                    else:
                        typer.echo(f"  ❌ Failed to index hashes")
                else:
                    typer.echo(f"  ❌ Failed to create record")
                
            except Exception as e:
                typer.echo(f"  ❌ Error: {e}")
                continue
        
        typer.echo(f"\nCompleted: {success_count}/{len(audio_files)} files indexed successfully")
        
    except Exception as e:
        typer.echo(f"Error: {e}", err=True)
        raise typer.Exit(1)


@app.command()
def stats():
    """Show system statistics."""
    try:
        stats = get_recognition_stats()
        
        typer.echo("📊 System Statistics")
        typer.echo("=" * 50)
        
        # Index stats
        index_stats = stats.get("index_stats", {})
        typer.echo(f"Hash index:")
        typer.echo(f"  Total hashes: {index_stats.get('total_hashes', 0):,}")
        typer.echo(f"  Memory used: {index_stats.get('memory_used_mb', 0):.1f} MB")
        
        # Database stats
        db_stats = stats.get("database_stats", {})
        typer.echo(f"\nDatabase:")
        typer.echo(f"  Total songs: {db_stats.get('total_songs', 0):,}")
        typer.echo(f"  Indexed songs: {db_stats.get('indexed_songs', 0):,}")
        typer.echo(f"  Total fingerprint hashes: {db_stats.get('total_hashes', 0):,}")
        
        # Top artists
        top_artists = db_stats.get('top_artists', [])
        if top_artists:
            typer.echo(f"\nTop artists:")
            for artist, count in top_artists[:5]:
                typer.echo(f"  {artist}: {count} songs")
        
        # System status
        ready = stats.get("system_ready", False)
        status = "🟢 Ready" if ready else "🔴 Not Ready"
        typer.echo(f"\nSystem status: {status}")
        
    except Exception as e:
        typer.echo(f"Error: {e}", err=True)
        raise typer.Exit(1)


@app.command()
def clear_index():
    """Clear the entire hash index (use with caution)."""
    confirm = typer.confirm("Are you sure you want to clear the entire index?")
    if not confirm:
        typer.echo("Cancelled")
        return
    
    try:
        redis_index = get_redis_index()
        success = redis_index.clear_index()
        
        if success:
            typer.echo("✅ Index cleared successfully")
        else:
            typer.echo("❌ Failed to clear index", err=True)
            raise typer.Exit(1)
    
    except Exception as e:
        typer.echo(f"Error: {e}", err=True)
        raise typer.Exit(1)


@app.command()
def init_db():
    """Initialize the database."""
    try:
        typer.echo("Initializing database...")
        init_database()
        typer.echo("✅ Database initialized successfully")
    
    except Exception as e:
        typer.echo(f"Error: {e}", err=True)
        raise typer.Exit(1)


if __name__ == "__main__":
    app()
