"""Quantization functions for frequency and time values."""

import numpy as np
from utils.config import settings


def frequency_to_bin(
    frequency: float,
    max_frequency: float = None,
    n_bins: int = None
) -> int:
    """
    Quantize frequency to discrete bin.
    
    Args:
        frequency: Frequency value in Hz
        max_frequency: Maximum frequency for quantization
        n_bins: Number of quantization bins
        
    Returns:
        Quantized frequency bin (0 to n_bins-1)
    """
    if max_frequency is None:
        max_frequency = settings.SAMPLE_RATE / 2  # Nyquist frequency
    if n_bins is None:
        n_bins = 2 ** settings.FREQ_QUANTIZATION_BITS
    
    # Clamp frequency to valid range
    frequency = np.clip(frequency, 0, max_frequency)
    
    # Linear quantization
    bin_idx = int((frequency / max_frequency) * (n_bins - 1))
    
    return min(bin_idx, n_bins - 1)


def time_to_bin(
    time_diff: float,
    max_time_diff: float = None,
    n_bins: int = None
) -> int:
    """
    Quantize time difference to discrete bin.
    
    Args:
        time_diff: Time difference in seconds
        max_time_diff: Maximum time difference for quantization
        n_bins: Number of quantization bins
        
    Returns:
        Quantized time bin (0 to n_bins-1)
    """
    if max_time_diff is None:
        max_time_diff = settings.ANCHOR_TARGET_TIME_MAX
    if n_bins is None:
        n_bins = 2 ** settings.TIME_QUANTIZATION_BITS
    
    # Clamp time difference to valid range
    time_diff = np.clip(time_diff, 0, max_time_diff)
    
    # Linear quantization
    bin_idx = int((time_diff / max_time_diff) * (n_bins - 1))
    
    return min(bin_idx, n_bins - 1)


def logarithmic_frequency_quantization(
    frequency: float,
    min_frequency: float = 300.0,
    max_frequency: float = 8000.0,
    n_bins: int = None
) -> int:
    """
    Quantize frequency using logarithmic scale (more perceptually relevant).
    
    Args:
        frequency: Frequency value in Hz
        min_frequency: Minimum frequency for quantization
        max_frequency: Maximum frequency for quantization
        n_bins: Number of quantization bins
        
    Returns:
        Quantized frequency bin
    """
    if n_bins is None:
        n_bins = 2 ** settings.FREQ_QUANTIZATION_BITS
    
    # Clamp frequency to valid range
    frequency = np.clip(frequency, min_frequency, max_frequency)
    
    # Logarithmic quantization
    log_min = np.log10(min_frequency)
    log_max = np.log10(max_frequency)
    log_freq = np.log10(frequency)
    
    # Map to bin
    normalized = (log_freq - log_min) / (log_max - log_min)
    bin_idx = int(normalized * (n_bins - 1))
    
    return min(bin_idx, n_bins - 1)


def mel_frequency_quantization(
    frequency: float,
    n_bins: int = None
) -> int:
    """
    Quantize frequency using mel scale.
    
    Args:
        frequency: Frequency value in Hz
        n_bins: Number of quantization bins
        
    Returns:
        Quantized frequency bin
    """
    if n_bins is None:
        n_bins = 2 ** settings.FREQ_QUANTIZATION_BITS
    
    # Convert to mel scale
    mel = 2595 * np.log10(1 + frequency / 700)
    
    # Normalize to [0, 1] range (assuming max frequency of 8000 Hz)
    max_mel = 2595 * np.log10(1 + 8000 / 700)
    normalized_mel = mel / max_mel
    
    # Quantize
    bin_idx = int(normalized_mel * (n_bins - 1))
    
    return min(bin_idx, n_bins - 1)


def quantize_peaks(peaks, quantization_method: str = "linear"):
    """
    Quantize a list of peaks to discrete bins.
    
    Args:
        peaks: List of Peak objects
        quantization_method: Method for frequency quantization
            ('linear', 'logarithmic', 'mel')
        
    Returns:
        List of tuples (time_bin, freq_bin, original_peak)
    """
    quantized_peaks = []
    
    for peak in peaks:
        # Quantize frequency based on method
        if quantization_method == "linear":
            freq_bin = frequency_to_bin(peak.frequency)
        elif quantization_method == "logarithmic":
            freq_bin = logarithmic_frequency_quantization(peak.frequency)
        elif quantization_method == "mel":
            freq_bin = mel_frequency_quantization(peak.frequency)
        else:
            raise ValueError(f"Unknown quantization method: {quantization_method}")
        
        # For time, we don't quantize individual peak times,
        # but rather time differences in hash generation
        quantized_peaks.append((peak.time, freq_bin, peak))
    
    return quantized_peaks


def pack_hash(
    freq1: int,
    freq2: int,
    time_diff: int,
    freq_bits: int = None,
    time_bits: int = None
) -> int:
    """
    Pack frequency pair and time difference into a single hash integer.
    
    Args:
        freq1: First frequency bin
        freq2: Second frequency bin
        time_diff: Time difference bin
        freq_bits: Number of bits for frequency
        time_bits: Number of bits for time
        
    Returns:
        Packed hash value
    """
    if freq_bits is None:
        freq_bits = settings.FREQ_QUANTIZATION_BITS
    if time_bits is None:
        time_bits = settings.TIME_QUANTIZATION_BITS
    
    # Ensure values fit in allocated bits
    max_freq = (1 << freq_bits) - 1
    max_time = (1 << time_bits) - 1
    
    freq1 = min(freq1, max_freq)
    freq2 = min(freq2, max_freq)
    time_diff = min(time_diff, max_time)
    
    # Pack: [freq1][freq2][time_diff]
    hash_value = (freq1 << (freq_bits + time_bits)) | (freq2 << time_bits) | time_diff
    
    return hash_value


def unpack_hash(
    hash_value: int,
    freq_bits: int = None,
    time_bits: int = None
) -> tuple[int, int, int]:
    """
    Unpack hash value back to frequency pair and time difference.
    
    Args:
        hash_value: Packed hash value
        freq_bits: Number of bits for frequency
        time_bits: Number of bits for time
        
    Returns:
        Tuple of (freq1, freq2, time_diff)
    """
    if freq_bits is None:
        freq_bits = settings.FREQ_QUANTIZATION_BITS
    if time_bits is None:
        time_bits = settings.TIME_QUANTIZATION_BITS
    
    # Create masks
    time_mask = (1 << time_bits) - 1
    freq_mask = (1 << freq_bits) - 1
    
    # Unpack
    time_diff = hash_value & time_mask
    freq2 = (hash_value >> time_bits) & freq_mask
    freq1 = (hash_value >> (time_bits + freq_bits)) & freq_mask
    
    return freq1, freq2, time_diff
