"""Audio preprocessing utilities for loading and basic operations."""

import numpy as np
import librosa
import soundfile as sf
from typing import Tuple, Optional, Union
from pathlib import Path
import io
from utils.config import settings


def load_audio_file(
    file_path: Union[str, Path, io.BytesIO],
    target_sample_rate: int = None,
    duration: Optional[float] = None,
    offset: float = 0.0
) -> Tuple[np.ndarray, int]:
    """
    Load audio file and return audio data with sample rate.
    
    Args:
        file_path: Path to audio file or BytesIO object
        target_sample_rate: Target sample rate for resampling
        duration: Maximum duration to load (seconds)
        offset: Start time offset (seconds)
        
    Returns:
        Tuple of (audio_data, sample_rate)
    """
    if target_sample_rate is None:
        target_sample_rate = settings.SAMPLE_RATE
    
    try:
        # Load audio using librosa
        audio, sr = librosa.load(
            file_path,
            sr=target_sample_rate,
            duration=duration,
            offset=offset,
            mono=True  # Convert to mono
        )
        
        return audio, sr
        
    except Exception as e:
        raise ValueError(f"Failed to load audio file: {str(e)}")


def save_audio_file(
    audio: np.ndarray,
    sample_rate: int,
    file_path: Union[str, Path],
    format: str = "WAV"
) -> None:
    """
    Save audio data to file.
    
    Args:
        audio: Audio data array
        sample_rate: Sample rate
        file_path: Output file path
        format: Audio format ('WAV', 'MP3', 'FLAC')
    """
    try:
        sf.write(file_path, audio, sample_rate, format=format)
    except Exception as e:
        raise ValueError(f"Failed to save audio file: {str(e)}")


def convert_to_mono(audio: np.ndarray) -> np.ndarray:
    """
    Convert stereo audio to mono by averaging channels.
    
    Args:
        audio: Audio array (mono or stereo)
        
    Returns:
        Mono audio array
    """
    if audio.ndim == 1:
        return audio  # Already mono
    elif audio.ndim == 2:
        return np.mean(audio, axis=0)  # Average stereo channels
    else:
        raise ValueError(f"Unsupported audio shape: {audio.shape}")


def normalize_audio(
    audio: np.ndarray,
    method: str = "peak",
    target_level: float = -3.0
) -> np.ndarray:
    """
    Normalize audio signal.
    
    Args:
        audio: Input audio array
        method: Normalization method ('peak', 'rms', 'lufs')
        target_level: Target level in dB
        
    Returns:
        Normalized audio array
    """
    if method == "peak":
        # Peak normalization
        peak = np.max(np.abs(audio))
        if peak > 0:
            target_linear = 10 ** (target_level / 20.0)
            return audio * (target_linear / peak)
        return audio
        
    elif method == "rms":
        # RMS normalization
        rms = np.sqrt(np.mean(audio ** 2))
        if rms > 0:
            target_linear = 10 ** (target_level / 20.0)
            return audio * (target_linear / rms)
        return audio
        
    else:
        raise ValueError(f"Unknown normalization method: {method}")


def trim_silence(
    audio: np.ndarray,
    sample_rate: int,
    threshold_db: float = -40.0,
    frame_length: int = 2048,
    hop_length: int = 512
) -> np.ndarray:
    """
    Trim leading and trailing silence from audio.
    
    Args:
        audio: Input audio array
        sample_rate: Sample rate
        threshold_db: Silence threshold in dB
        frame_length: Frame length for analysis
        hop_length: Hop length for analysis
        
    Returns:
        Trimmed audio array
    """
    # Use librosa's trim function
    trimmed_audio, _ = librosa.effects.trim(
        audio,
        top_db=-threshold_db,
        frame_length=frame_length,
        hop_length=hop_length
    )
    
    return trimmed_audio


def apply_gain(audio: np.ndarray, gain_db: float) -> np.ndarray:
    """
    Apply gain to audio signal.
    
    Args:
        audio: Input audio array
        gain_db: Gain in decibels
        
    Returns:
        Audio with applied gain
    """
    gain_linear = 10 ** (gain_db / 20.0)
    return audio * gain_linear


def detect_clipping(audio: np.ndarray, threshold: float = 0.99) -> bool:
    """
    Detect if audio signal is clipped.
    
    Args:
        audio: Input audio array
        threshold: Clipping threshold (0.0 to 1.0)
        
    Returns:
        True if clipping is detected
    """
    return np.any(np.abs(audio) >= threshold)


def get_audio_duration(audio: np.ndarray, sample_rate: int) -> float:
    """
    Get duration of audio signal in seconds.
    
    Args:
        audio: Audio array
        sample_rate: Sample rate
        
    Returns:
        Duration in seconds
    """
    return len(audio) / sample_rate


def split_audio_chunks(
    audio: np.ndarray,
    sample_rate: int,
    chunk_duration: float,
    overlap: float = 0.0
) -> list[np.ndarray]:
    """
    Split audio into overlapping chunks.
    
    Args:
        audio: Input audio array
        sample_rate: Sample rate
        chunk_duration: Duration of each chunk in seconds
        overlap: Overlap between chunks (0.0 to 1.0)
        
    Returns:
        List of audio chunks
    """
    chunk_samples = int(chunk_duration * sample_rate)
    hop_samples = int(chunk_samples * (1.0 - overlap))
    
    chunks = []
    start = 0
    
    while start + chunk_samples <= len(audio):
        chunk = audio[start:start + chunk_samples]
        chunks.append(chunk)
        start += hop_samples
    
    # Add the last chunk if there's remaining audio
    if start < len(audio):
        remaining = audio[start:]
        # Pad with zeros if necessary
        if len(remaining) < chunk_samples:
            padded = np.zeros(chunk_samples)
            padded[:len(remaining)] = remaining
            chunks.append(padded)
        else:
            chunks.append(remaining)
    
    return chunks


def validate_audio_format(
    audio: np.ndarray,
    sample_rate: int,
    max_duration: float = None
) -> bool:
    """
    Validate audio format and constraints.
    
    Args:
        audio: Audio array
        sample_rate: Sample rate
        max_duration: Maximum allowed duration in seconds
        
    Returns:
        True if audio is valid
        
    Raises:
        ValueError: If audio doesn't meet requirements
    """
    # Check if audio is not empty
    if len(audio) == 0:
        raise ValueError("Audio is empty")
    
    # Check sample rate
    if sample_rate <= 0:
        raise ValueError(f"Invalid sample rate: {sample_rate}")
    
    # Check duration
    duration = get_audio_duration(audio, sample_rate)
    if max_duration is not None and duration > max_duration:
        raise ValueError(f"Audio duration {duration:.1f}s exceeds maximum {max_duration}s")
    
    # Check for NaN or infinite values
    if not np.isfinite(audio).all():
        raise ValueError("Audio contains NaN or infinite values")
    
    # Check dynamic range
    if np.max(np.abs(audio)) == 0:
        raise ValueError("Audio has no signal (all zeros)")
    
    return True
