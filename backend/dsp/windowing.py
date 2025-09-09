"""Window functions and Short-Time Fourier Transform implementation."""

import numpy as np
from typing import Tuple, Optional
from scipy import signal
from utils.config import settings


def apply_window(signal_data: np.ndarray, window_type: str = "hann") -> np.ndarray:
    """
    Apply a window function to the signal.
    
    Args:
        signal_data: Input signal array
        window_type: Type of window ('hann', 'hamming', 'blackman', 'rectangular')
        
    Returns:
        Windowed signal
    """
    if window_type == "hann":
        window = np.hanning(len(signal_data))
    elif window_type == "hamming":
        window = np.hamming(len(signal_data))
    elif window_type == "blackman":
        window = np.blackman(len(signal_data))
    elif window_type == "rectangular":
        window = np.ones(len(signal_data))
    else:
        raise ValueError(f"Unknown window type: {window_type}")
    
    return signal_data * window


def compute_stft(
    audio: np.ndarray,
    sample_rate: int = None,
    n_fft: int = None,
    hop_length: int = None,
    window: str = "hann"
) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    Compute Short-Time Fourier Transform of audio signal.
    
    Args:
        audio: Input audio signal
        sample_rate: Sample rate of the audio
        n_fft: FFT window size
        hop_length: Hop size between frames
        window: Window function type
        
    Returns:
        Tuple of (frequencies, times, STFT_matrix)
        - frequencies: Array of frequency bins
        - times: Array of time frames
        - STFT_matrix: Complex STFT matrix (freq x time)
    """
    # Use default values from settings if not provided
    if sample_rate is None:
        sample_rate = settings.SAMPLE_RATE
    if n_fft is None:
        n_fft = settings.N_FFT
    if hop_length is None:
        hop_length = settings.HOP_LENGTH
    
    # Compute STFT using scipy
    frequencies, times, stft_matrix = signal.stft(
        audio,
        fs=sample_rate,
        window=window,
        nperseg=n_fft,
        noverlap=n_fft - hop_length,
        return_onesided=True,
        boundary='zeros',
        padded=True
    )
    
    return frequencies, times, stft_matrix


def compute_spectrogram(
    audio: np.ndarray,
    sample_rate: int = None,
    n_fft: int = None,
    hop_length: int = None,
    window: str = "hann",
    power: float = 2.0
) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    Compute spectrogram (magnitude squared STFT).
    
    Args:
        audio: Input audio signal
        sample_rate: Sample rate of the audio
        n_fft: FFT window size
        hop_length: Hop size between frames
        window: Window function type
        power: Exponent for magnitude (2.0 for power spectrogram)
        
    Returns:
        Tuple of (frequencies, times, spectrogram)
    """
    frequencies, times, stft_matrix = compute_stft(
        audio, sample_rate, n_fft, hop_length, window
    )
    
    # Compute magnitude spectrogram
    spectrogram = np.abs(stft_matrix) ** power
    
    return frequencies, times, spectrogram


def preprocess_audio(
    audio: np.ndarray,
    sample_rate: int,
    target_sample_rate: int = None,
    normalize: bool = True
) -> Tuple[np.ndarray, int]:
    """
    Preprocess audio signal: resample and normalize.
    
    Args:
        audio: Input audio signal
        sample_rate: Original sample rate
        target_sample_rate: Target sample rate for resampling
        normalize: Whether to normalize the audio
        
    Returns:
        Tuple of (processed_audio, final_sample_rate)
    """
    if target_sample_rate is None:
        target_sample_rate = settings.SAMPLE_RATE
    
    processed_audio = audio.copy()
    
    # Resample if necessary
    if sample_rate != target_sample_rate:
        # Calculate resampling ratio
        ratio = target_sample_rate / sample_rate
        # Use scipy's resample for high-quality resampling
        num_samples = int(len(audio) * ratio)
        processed_audio = signal.resample(audio, num_samples)
    
    # Normalize to [-1, 1] range
    if normalize:
        max_val = np.max(np.abs(processed_audio))
        if max_val > 0:
            processed_audio = processed_audio / max_val
    
    return processed_audio, target_sample_rate


def db_to_linear(db_value: float) -> float:
    """Convert decibel value to linear scale."""
    return 10 ** (db_value / 20.0)


def linear_to_db(linear_value: float, ref: float = 1.0, amin: float = 1e-10) -> float:
    """Convert linear value to decibel scale."""
    return 20.0 * np.log10(np.maximum(amin, linear_value) / ref)


def apply_pre_emphasis(audio: np.ndarray, coeff: float = 0.97) -> np.ndarray:
    """
    Apply pre-emphasis filter to boost high frequencies.
    
    Args:
        audio: Input audio signal
        coeff: Pre-emphasis coefficient
        
    Returns:
        Pre-emphasized audio signal
    """
    return np.append(audio[0], audio[1:] - coeff * audio[:-1])
