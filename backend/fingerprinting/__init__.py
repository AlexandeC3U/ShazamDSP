"""Audio fingerprinting module for hash generation."""

from .hash import (
    generate_hashes, create_fingerprint, AudioHash,
    filter_common_hashes, deduplicate_hashes, analyze_hash_distribution
)
from .quantization import (
    frequency_to_bin, time_to_bin, quantize_peaks,
    pack_hash, unpack_hash, logarithmic_frequency_quantization
)

__all__ = [
    "generate_hashes", "create_fingerprint", "AudioHash",
    "filter_common_hashes", "deduplicate_hashes", "analyze_hash_distribution",
    "frequency_to_bin", "time_to_bin", "quantize_peaks",
    "pack_hash", "unpack_hash", "logarithmic_frequency_quantization"
]
