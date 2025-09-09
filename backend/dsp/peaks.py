"""Peak detection and constellation map generation."""

import numpy as np
from typing import List, Tuple, Optional
from scipy.ndimage import maximum_filter, minimum_filter
from scipy import ndimage
from utils.config import settings


class Peak:
    """Represents a spectral peak with time and frequency coordinates."""
    
    def __init__(self, time: float, frequency: float, magnitude: float = 0.0):
        self.time = time
        self.frequency = frequency
        self.magnitude = magnitude
    
    def __repr__(self) -> str:
        return f"Peak(t={self.time:.3f}s, f={self.frequency:.1f}Hz, mag={self.magnitude:.3f})"


def detect_peaks(
    spectrogram: np.ndarray,
    frequencies: np.ndarray,
    times: np.ndarray,
    neighborhood_time: int = None,
    neighborhood_freq: int = None,
    threshold_factor: float = None,
    min_separation_time: float = None,
    min_separation_freq: float = None
) -> List[Peak]:
    """
    Detect spectral peaks in a spectrogram using local maxima detection.
    
    Args:
        spectrogram: 2D spectrogram array (freq x time)
        frequencies: Array of frequency values
        times: Array of time values
        neighborhood_time: Size of time neighborhood for peak detection
        neighborhood_freq: Size of frequency neighborhood for peak detection
        threshold_factor: Factor above noise floor for peak threshold
        min_separation_time: Minimum time separation between peaks (seconds)
        min_separation_freq: Minimum frequency separation between peaks (Hz)
        
    Returns:
        List of Peak objects
    """
    # Use default values from settings if not provided
    if neighborhood_time is None:
        neighborhood_time = settings.NEIGHBORHOOD_TIME
    if neighborhood_freq is None:
        neighborhood_freq = settings.NEIGHBORHOOD_FREQ
    if threshold_factor is None:
        threshold_factor = settings.PEAK_THRESHOLD_FACTOR
    if min_separation_time is None:
        min_separation_time = settings.MIN_PEAK_SEPARATION_TIME
    if min_separation_freq is None:
        min_separation_freq = settings.MIN_PEAK_SEPARATION_FREQ
    
    # Convert to log scale for better peak detection
    log_spec = np.log10(spectrogram + 1e-10)
    
    # Define neighborhood structure for local maxima
    neighborhood = np.ones((neighborhood_freq, neighborhood_time))
    
    # Find local maxima
    local_maxima = maximum_filter(log_spec, footprint=neighborhood) == log_spec
    
    # Compute adaptive threshold based on local noise floor
    # Use minimum filter to estimate local noise floor
    noise_floor = minimum_filter(log_spec, size=(neighborhood_freq * 2, neighborhood_time * 2))
    threshold = noise_floor + threshold_factor * np.std(log_spec)
    
    # Apply threshold
    above_threshold = log_spec > threshold
    
    # Combine conditions: local maxima AND above threshold
    peak_mask = local_maxima & above_threshold
    
    # Get peak coordinates
    freq_indices, time_indices = np.where(peak_mask)
    
    # Convert indices to actual time and frequency values
    peaks = []
    for freq_idx, time_idx in zip(freq_indices, time_indices):
        time_val = times[time_idx]
        freq_val = frequencies[freq_idx]
        magnitude = spectrogram[freq_idx, time_idx]
        
        peaks.append(Peak(time_val, freq_val, magnitude))
    
    # Apply minimum separation constraints
    if min_separation_time > 0 or min_separation_freq > 0:
        peaks = _apply_peak_separation(peaks, min_separation_time, min_separation_freq)
    
    # Sort peaks by magnitude (strongest first)
    peaks.sort(key=lambda p: p.magnitude, reverse=True)
    
    return peaks


def _apply_peak_separation(
    peaks: List[Peak],
    min_time_sep: float,
    min_freq_sep: float
) -> List[Peak]:
    """
    Apply minimum separation constraints between peaks.
    
    Args:
        peaks: List of peaks
        min_time_sep: Minimum time separation (seconds)
        min_freq_sep: Minimum frequency separation (Hz)
        
    Returns:
        Filtered list of peaks
    """
    if not peaks:
        return peaks
    
    # Sort by magnitude (strongest first)
    sorted_peaks = sorted(peaks, key=lambda p: p.magnitude, reverse=True)
    
    filtered_peaks = []
    
    for peak in sorted_peaks:
        # Check if this peak is too close to any already selected peak
        too_close = False
        
        for selected_peak in filtered_peaks:
            time_diff = abs(peak.time - selected_peak.time)
            freq_diff = abs(peak.frequency - selected_peak.frequency)
            
            if time_diff < min_time_sep and freq_diff < min_freq_sep:
                too_close = True
                break
        
        if not too_close:
            filtered_peaks.append(peak)
    
    return filtered_peaks


def create_constellation_map(
    spectrogram: np.ndarray,
    frequencies: np.ndarray,
    times: np.ndarray,
    max_peaks: Optional[int] = None,
    **peak_detection_kwargs
) -> List[Peak]:
    """
    Create a constellation map from a spectrogram.
    
    Args:
        spectrogram: 2D spectrogram array
        frequencies: Array of frequency values
        times: Array of time values
        max_peaks: Maximum number of peaks to return
        **peak_detection_kwargs: Additional arguments for peak detection
        
    Returns:
        List of Peak objects representing the constellation map
    """
    peaks = detect_peaks(
        spectrogram, frequencies, times, **peak_detection_kwargs
    )
    
    # Limit number of peaks if specified
    if max_peaks is not None and len(peaks) > max_peaks:
        peaks = peaks[:max_peaks]
    
    return peaks


def peaks_to_coordinates(peaks: List[Peak]) -> Tuple[np.ndarray, np.ndarray]:
    """
    Convert list of peaks to coordinate arrays.
    
    Args:
        peaks: List of Peak objects
        
    Returns:
        Tuple of (times, frequencies) arrays
    """
    if not peaks:
        return np.array([]), np.array([])
    
    times = np.array([peak.time for peak in peaks])
    frequencies = np.array([peak.frequency for peak in peaks])
    
    return times, frequencies


def filter_peaks_by_frequency_range(
    peaks: List[Peak],
    min_freq: float = 300.0,
    max_freq: float = 8000.0
) -> List[Peak]:
    """
    Filter peaks by frequency range to focus on musically relevant frequencies.
    
    Args:
        peaks: List of peaks
        min_freq: Minimum frequency (Hz)
        max_freq: Maximum frequency (Hz)
        
    Returns:
        Filtered list of peaks
    """
    return [
        peak for peak in peaks
        if min_freq <= peak.frequency <= max_freq
    ]


def adaptive_peak_picking(
    spectrogram: np.ndarray,
    frequencies: np.ndarray,
    times: np.ndarray,
    percentile: float = 95.0
) -> List[Peak]:
    """
    Adaptive peak picking using percentile-based thresholding.
    
    Args:
        spectrogram: 2D spectrogram array
        frequencies: Array of frequency values
        times: Array of time values
        percentile: Percentile for threshold calculation
        
    Returns:
        List of Peak objects
    """
    # Calculate adaptive threshold
    threshold = np.percentile(spectrogram, percentile)
    
    # Find peaks above threshold
    above_threshold = spectrogram > threshold
    
    # Find local maxima in a small neighborhood
    local_maxima = maximum_filter(
        spectrogram,
        size=(3, 3)
    ) == spectrogram
    
    # Combine conditions
    peak_mask = above_threshold & local_maxima
    
    # Get peak coordinates
    freq_indices, time_indices = np.where(peak_mask)
    
    # Convert to Peak objects
    peaks = []
    for freq_idx, time_idx in zip(freq_indices, time_indices):
        time_val = times[time_idx]
        freq_val = frequencies[freq_idx]
        magnitude = spectrogram[freq_idx, time_idx]
        
        peaks.append(Peak(time_val, freq_val, magnitude))
    
    return peaks
