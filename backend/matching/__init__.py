"""Matching module for music recognition."""

from .recognition import (
    recognize_song, create_offset_histogram, MatchResult, OffsetHistogram,
    batch_recognize, analyze_recognition_quality, get_recognition_stats
)

__all__ = [
    "recognize_song", "create_offset_histogram", "MatchResult", "OffsetHistogram",
    "batch_recognize", "analyze_recognition_quality", "get_recognition_stats"
]
