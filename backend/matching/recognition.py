"""Music recognition using offset histogram matching."""

import numpy as np
import logging
from typing import List, Dict, Tuple, Optional, NamedTuple
from collections import defaultdict, Counter
from dataclasses import dataclass
from fingerprinting.hash import AudioHash
from database import get_redis_index, get_metadata_manager
from utils.config import settings

logger = logging.getLogger(__name__)


@dataclass
class MatchResult:
    """Result of a song recognition attempt."""
    song_id: str
    title: str
    artist: str
    confidence: float
    offset: float  # Offset in seconds into the original song
    matches: int   # Number of matching hashes
    total_query_hashes: int
    processing_time: float


class OffsetHistogram:
    """Histogram for tracking time offsets between query and reference hashes."""
    
    def __init__(self, bin_size: float = 0.1):
        """
        Initialize offset histogram.
        
        Args:
            bin_size: Size of histogram bins in seconds
        """
        self.bin_size = bin_size
        self.histogram: Dict[int, int] = defaultdict(int)
        self.raw_offsets: List[float] = []
    
    def add_offset(self, offset: float):
        """Add an offset to the histogram."""
        bin_idx = int(offset / self.bin_size)
        self.histogram[bin_idx] += 1
        self.raw_offsets.append(offset)
    
    def get_peak(self) -> Tuple[float, int]:
        """
        Get the peak bin and its count.
        
        Returns:
            Tuple of (peak_offset, peak_count)
        """
        if not self.histogram:
            return 0.0, 0
        
        peak_bin = max(self.histogram.keys(), key=lambda k: self.histogram[k])
        peak_count = self.histogram[peak_bin]
        peak_offset = peak_bin * self.bin_size
        
        return peak_offset, peak_count
    
    def get_confidence(self, total_hashes: int) -> float:
        """
        Calculate confidence score based on peak prominence.
        
        Args:
            total_hashes: Total number of query hashes
            
        Returns:
            Confidence score between 0 and 1
        """
        if total_hashes == 0:
            return 0.0
        
        peak_offset, peak_count = self.get_peak()
        
        # Basic confidence: ratio of matching hashes
        base_confidence = peak_count / total_hashes
        
        # Boost confidence if peak is prominent compared to other bins
        if len(self.histogram) > 1:
            sorted_counts = sorted(self.histogram.values(), reverse=True)
            if len(sorted_counts) > 1:
                prominence = sorted_counts[0] / (sorted_counts[1] + 1)  # Avoid division by zero
                prominence_boost = min(prominence / 2.0, 1.0)
                base_confidence *= (1.0 + prominence_boost)
        
        return min(base_confidence, 1.0)


def create_offset_histogram(
    query_hashes: List[AudioHash],
    reference_matches: Dict[int, List[Tuple[str, float]]],
    song_id: str
) -> OffsetHistogram:
    """
    Create offset histogram for a specific song.
    
    Args:
        query_hashes: List of query hashes
        reference_matches: Dictionary of hash matches from database
        song_id: Target song ID
        
    Returns:
        OffsetHistogram object
    """
    histogram = OffsetHistogram()
    
    for query_hash in query_hashes:
        if query_hash.hash_value in reference_matches:
            matches = reference_matches[query_hash.hash_value]
            
            for ref_song_id, ref_time_offset in matches:
                if ref_song_id == song_id:
                    # Calculate time offset: reference_time - query_time
                    offset = ref_time_offset - query_hash.time_offset
                    histogram.add_offset(offset)
    
    return histogram


def recognize_song(
    query_hashes: List[AudioHash],
    min_confidence: float = None,
    min_matches: int = None,
    max_candidates: int = 50
) -> Optional[MatchResult]:
    """
    Recognize a song from query hashes.
    
    Args:
        query_hashes: List of AudioHash objects from query
        min_confidence: Minimum confidence threshold
        min_matches: Minimum number of hash matches required
        max_candidates: Maximum number of candidate songs to consider
        
    Returns:
        MatchResult if a match is found, None otherwise
    """
    if not query_hashes:
        logger.warning("No query hashes provided")
        return None
    
    if min_confidence is None:
        min_confidence = settings.MIN_MATCH_CONFIDENCE
    if min_matches is None:
        min_matches = settings.MIN_HASH_MATCHES
    
    start_time = time.time()
    
    try:
        # Query the hash index
        redis_index = get_redis_index()
        reference_matches = redis_index.query_hashes(query_hashes)
        
        if not reference_matches:
            logger.info("No hash matches found in database")
            return None
        
        # Count matches per song
        song_match_counts = Counter()
        for hash_value, matches in reference_matches.items():
            for song_id, _ in matches:
                song_match_counts[song_id] += 1
        
        # Get top candidate songs
        top_candidates = song_match_counts.most_common(max_candidates)
        
        if not top_candidates:
            logger.info("No candidate songs found")
            return None
        
        logger.info(f"Found {len(top_candidates)} candidate songs")
        
        # Analyze each candidate using offset histograms
        best_match = None
        best_confidence = 0.0
        
        metadata_manager = get_metadata_manager()
        
        for song_id, match_count in top_candidates:
            if match_count < min_matches:
                continue
            
            # Create offset histogram for this song
            histogram = create_offset_histogram(query_hashes, reference_matches, song_id)
            
            # Calculate confidence
            confidence = histogram.get_confidence(len(query_hashes))
            peak_offset, peak_count = histogram.get_peak()
            
            logger.debug(f"Song {song_id}: {peak_count} matches, confidence {confidence:.3f}")
            
            # Check if this is the best match so far
            if confidence > best_confidence and confidence >= min_confidence:
                # Get song metadata
                song_metadata = metadata_manager.get_song(song_id)
                if song_metadata:
                    best_confidence = confidence
                    best_match = MatchResult(
                        song_id=song_id,
                        title=song_metadata.title,
                        artist=song_metadata.artist,
                        confidence=confidence,
                        offset=peak_offset,
                        matches=peak_count,
                        total_query_hashes=len(query_hashes),
                        processing_time=0.0  # Will be set below
                    )
        
        processing_time = time.time() - start_time
        
        if best_match:
            best_match.processing_time = processing_time
            logger.info(f"Match found: {best_match.artist} - {best_match.title} "
                       f"(confidence: {best_match.confidence:.3f})")
        else:
            logger.info("No confident matches found")
        
        return best_match
        
    except Exception as e:
        logger.error(f"Error during song recognition: {e}")
        return None


def batch_recognize(
    audio_chunks: List[np.ndarray],
    sample_rate: int,
    chunk_duration: float = 10.0
) -> List[Optional[MatchResult]]:
    """
    Recognize multiple audio chunks in batch.
    
    Args:
        audio_chunks: List of audio arrays
        sample_rate: Sample rate of audio
        chunk_duration: Duration of each chunk in seconds
        
    Returns:
        List of MatchResult objects (None for no matches)
    """
    from fingerprinting import create_fingerprint
    
    results = []
    
    for i, audio_chunk in enumerate(audio_chunks):
        logger.info(f"Processing chunk {i+1}/{len(audio_chunks)}")
        
        try:
            # Create fingerprint for this chunk
            hashes = create_fingerprint(audio_chunk, sample_rate)
            
            # Recognize song
            result = recognize_song(hashes)
            results.append(result)
            
        except Exception as e:
            logger.error(f"Error processing chunk {i+1}: {e}")
            results.append(None)
    
    return results


def analyze_recognition_quality(
    query_hashes: List[AudioHash],
    match_result: MatchResult
) -> Dict[str, float]:
    """
    Analyze the quality of a recognition result.
    
    Args:
        query_hashes: Original query hashes
        match_result: Recognition result
        
    Returns:
        Dictionary with quality metrics
    """
    if not match_result:
        return {"quality_score": 0.0}
    
    # Calculate various quality metrics
    match_ratio = match_result.matches / match_result.total_query_hashes
    
    # Time distribution analysis (if we had access to the offset histogram)
    # This would require refactoring to return more detailed results
    
    # Speed metric
    hashes_per_second = match_result.total_query_hashes / match_result.processing_time
    
    # Overall quality score
    quality_score = match_result.confidence * match_ratio
    
    return {
        "quality_score": quality_score,
        "match_ratio": match_ratio,
        "confidence": match_result.confidence,
        "processing_speed": hashes_per_second,
        "total_matches": match_result.matches
    }


def get_recognition_stats() -> Dict[str, any]:
    """
    Get statistics about the recognition system.
    
    Returns:
        Dictionary with system statistics
    """
    try:
        redis_index = get_redis_index()
        metadata_manager = get_metadata_manager()
        
        index_stats = redis_index.get_index_stats()
        db_stats = metadata_manager.get_stats()
        
        return {
            "index_stats": index_stats,
            "database_stats": db_stats,
            "system_ready": index_stats.get("total_hashes", 0) > 0
        }
        
    except Exception as e:
        logger.error(f"Error getting recognition stats: {e}")
        return {"system_ready": False}


# Import time module for timing
import time
