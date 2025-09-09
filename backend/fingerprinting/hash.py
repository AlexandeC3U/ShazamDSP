"""Hash generation for audio fingerprinting."""

import numpy as np
from typing import List, Tuple, Dict, Set
from dataclasses import dataclass
from dsp.peaks import Peak
from .quantization import quantize_peaks, time_to_bin, pack_hash
from utils.config import settings


@dataclass
class AudioHash:
    """Represents a single audio fingerprint hash."""
    hash_value: int
    time_offset: float
    
    def __hash__(self) -> int:
        return self.hash_value
    
    def __eq__(self, other) -> bool:
        return isinstance(other, AudioHash) and self.hash_value == other.hash_value


def generate_hashes(
    peaks: List[Peak],
    fan_out_factor: int = None,
    min_time_diff: float = None,
    max_time_diff: float = None,
    quantization_method: str = "linear"
) -> List[AudioHash]:
    """
    Generate hashes from constellation peaks using anchor-target pairing.
    
    Args:
        peaks: List of Peak objects
        fan_out_factor: Number of target peaks per anchor
        min_time_diff: Minimum time difference between anchor and target
        max_time_diff: Maximum time difference between anchor and target
        quantization_method: Frequency quantization method
        
    Returns:
        List of AudioHash objects
    """
    if fan_out_factor is None:
        fan_out_factor = settings.FAN_OUT_FACTOR
    if min_time_diff is None:
        min_time_diff = settings.ANCHOR_TARGET_TIME_MIN
    if max_time_diff is None:
        max_time_diff = settings.ANCHOR_TARGET_TIME_MAX
    
    # Quantize peaks
    quantized_peaks = quantize_peaks(peaks, quantization_method)
    
    # Sort peaks by time
    quantized_peaks.sort(key=lambda x: x[0])  # Sort by time
    
    hashes = []
    
    # Generate anchor-target pairs
    for i, (anchor_time, anchor_freq, anchor_peak) in enumerate(quantized_peaks):
        targets_found = 0
        
        # Look for target peaks within time window
        for j in range(i + 1, len(quantized_peaks)):
            target_time, target_freq, target_peak = quantized_peaks[j]
            
            time_diff = target_time - anchor_time
            
            # Check if target is within valid time range
            if time_diff < min_time_diff:
                continue
            if time_diff > max_time_diff:
                break  # No more valid targets (sorted by time)
            
            # Quantize time difference
            time_diff_bin = time_to_bin(time_diff, max_time_diff)
            
            # Create hash from anchor frequency, target frequency, and time difference
            hash_value = pack_hash(anchor_freq, target_freq, time_diff_bin)
            
            # Create AudioHash object
            audio_hash = AudioHash(hash_value, anchor_time)
            hashes.append(audio_hash)
            
            targets_found += 1
            if targets_found >= fan_out_factor:
                break
    
    return hashes


def generate_hashes_with_combinatorial_pairs(
    peaks: List[Peak],
    max_pairs_per_anchor: int = None,
    min_time_diff: float = None,
    max_time_diff: float = None,
    quantization_method: str = "linear"
) -> List[AudioHash]:
    """
    Generate hashes using all valid combinatorial pairs within time constraints.
    
    Args:
        peaks: List of Peak objects
        max_pairs_per_anchor: Maximum pairs per anchor (None for unlimited)
        min_time_diff: Minimum time difference
        max_time_diff: Maximum time difference
        quantization_method: Frequency quantization method
        
    Returns:
        List of AudioHash objects
    """
    if min_time_diff is None:
        min_time_diff = settings.ANCHOR_TARGET_TIME_MIN
    if max_time_diff is None:
        max_time_diff = settings.ANCHOR_TARGET_TIME_MAX
    
    # Quantize and sort peaks
    quantized_peaks = quantize_peaks(peaks, quantization_method)
    quantized_peaks.sort(key=lambda x: x[0])
    
    hashes = []
    
    for i, (anchor_time, anchor_freq, _) in enumerate(quantized_peaks):
        pairs_count = 0
        
        for j in range(i + 1, len(quantized_peaks)):
            target_time, target_freq, _ = quantized_peaks[j]
            time_diff = target_time - anchor_time
            
            if time_diff < min_time_diff:
                continue
            if time_diff > max_time_diff:
                break
            
            # Create hash
            time_diff_bin = time_to_bin(time_diff, max_time_diff)
            hash_value = pack_hash(anchor_freq, target_freq, time_diff_bin)
            
            hashes.append(AudioHash(hash_value, anchor_time))
            
            pairs_count += 1
            if max_pairs_per_anchor and pairs_count >= max_pairs_per_anchor:
                break
    
    return hashes


def filter_common_hashes(
    hashes: List[AudioHash],
    max_occurrences: int = 100
) -> List[AudioHash]:
    """
    Filter out overly common hashes that provide little discriminative power.
    
    Args:
        hashes: List of AudioHash objects
        max_occurrences: Maximum allowed occurrences for a hash
        
    Returns:
        Filtered list of hashes
    """
    # Count hash occurrences
    hash_counts: Dict[int, int] = {}
    for audio_hash in hashes:
        hash_counts[audio_hash.hash_value] = hash_counts.get(audio_hash.hash_value, 0) + 1
    
    # Filter out common hashes
    filtered_hashes = [
        audio_hash for audio_hash in hashes
        if hash_counts[audio_hash.hash_value] <= max_occurrences
    ]
    
    return filtered_hashes


def deduplicate_hashes(hashes: List[AudioHash]) -> List[AudioHash]:
    """
    Remove duplicate hashes while preserving the first occurrence.
    
    Args:
        hashes: List of AudioHash objects
        
    Returns:
        Deduplicated list of hashes
    """
    seen_hashes: Set[int] = set()
    unique_hashes = []
    
    for audio_hash in hashes:
        if audio_hash.hash_value not in seen_hashes:
            seen_hashes.add(audio_hash.hash_value)
            unique_hashes.append(audio_hash)
    
    return unique_hashes


def create_fingerprint(
    audio_data: np.ndarray,
    sample_rate: int,
    method: str = "standard"
) -> List[AudioHash]:
    """
    Create complete audio fingerprint from raw audio data.
    
    Args:
        audio_data: Raw audio signal
        sample_rate: Sample rate of audio
        method: Fingerprinting method ('standard', 'combinatorial')
        
    Returns:
        List of AudioHash objects representing the fingerprint
    """
    from dsp import compute_spectrogram, create_constellation_map
    
    # Compute spectrogram
    frequencies, times, spectrogram = compute_spectrogram(
        audio_data, sample_rate
    )
    
    # Create constellation map
    peaks = create_constellation_map(spectrogram, frequencies, times)
    
    # Generate hashes based on method
    if method == "standard":
        hashes = generate_hashes(peaks)
    elif method == "combinatorial":
        hashes = generate_hashes_with_combinatorial_pairs(peaks)
    else:
        raise ValueError(f"Unknown fingerprinting method: {method}")
    
    # Apply filtering and deduplication
    hashes = filter_common_hashes(hashes)
    hashes = deduplicate_hashes(hashes)
    
    return hashes


def hash_to_string(hash_value: int) -> str:
    """Convert hash integer to hexadecimal string."""
    return f"{hash_value:08x}"


def string_to_hash(hash_string: str) -> int:
    """Convert hexadecimal string back to hash integer."""
    return int(hash_string, 16)


def analyze_hash_distribution(hashes: List[AudioHash]) -> Dict[str, float]:
    """
    Analyze the distribution of hashes for quality assessment.
    
    Args:
        hashes: List of AudioHash objects
        
    Returns:
        Dictionary with distribution statistics
    """
    if not hashes:
        return {"total_hashes": 0}
    
    hash_values = [h.hash_value for h in hashes]
    unique_hashes = len(set(hash_values))
    
    # Calculate collision rate
    collision_rate = 1.0 - (unique_hashes / len(hashes))
    
    # Calculate time distribution
    time_offsets = [h.time_offset for h in hashes]
    time_span = max(time_offsets) - min(time_offsets)
    
    # Calculate density (hashes per second)
    density = len(hashes) / time_span if time_span > 0 else 0
    
    return {
        "total_hashes": len(hashes),
        "unique_hashes": unique_hashes,
        "collision_rate": collision_rate,
        "time_span": time_span,
        "hash_density": density,
        "avg_time_offset": np.mean(time_offsets),
        "std_time_offset": np.std(time_offsets)
    }
