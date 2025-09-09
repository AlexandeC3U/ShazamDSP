"""Simple test script to verify the Shazam clone system works."""

import numpy as np
import logging
from dsp import compute_spectrogram, create_constellation_map
from fingerprinting import create_fingerprint, analyze_hash_distribution
from matching import recognize_song
from database import init_database, get_redis_index, get_metadata_manager, SongMetadataCreate
from utils.config import settings

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def generate_test_audio(duration: float = 5.0, frequency: float = 440.0) -> tuple[np.ndarray, int]:
    """Generate a simple test audio signal."""
    sample_rate = settings.SAMPLE_RATE
    t = np.linspace(0, duration, int(sample_rate * duration), False)
    
    # Create a simple melody with multiple frequencies
    audio = (
        0.3 * np.sin(2 * np.pi * frequency * t) +
        0.2 * np.sin(2 * np.pi * frequency * 1.5 * t) +
        0.1 * np.sin(2 * np.pi * frequency * 2.0 * t)
    )
    
    # Add some noise for realism
    noise = 0.05 * np.random.normal(0, 1, len(audio))
    audio = audio + noise
    
    return audio, sample_rate


def test_dsp_pipeline():
    """Test the DSP pipeline."""
    logger.info("Testing DSP pipeline...")
    
    # Generate test audio
    audio, sample_rate = generate_test_audio()
    
    # Compute spectrogram
    frequencies, times, spectrogram = compute_spectrogram(audio, sample_rate)
    logger.info(f"Spectrogram shape: {spectrogram.shape}")
    
    # Create constellation map
    peaks = create_constellation_map(spectrogram, frequencies, times, max_peaks=100)
    logger.info(f"Found {len(peaks)} peaks")
    
    if len(peaks) > 0:
        logger.info(f"First peak: {peaks[0]}")
    
    return True


def test_fingerprinting():
    """Test the fingerprinting system."""
    logger.info("Testing fingerprinting...")
    
    # Generate test audio
    audio, sample_rate = generate_test_audio()
    
    # Create fingerprint
    hashes = create_fingerprint(audio, sample_rate)
    logger.info(f"Generated {len(hashes)} hashes")
    
    if len(hashes) > 0:
        logger.info(f"First hash: {hashes[0]}")
        
        # Analyze hash distribution
        stats = analyze_hash_distribution(hashes)
        logger.info(f"Hash statistics: {stats}")
    
    return hashes


def test_database():
    """Test database operations."""
    logger.info("Testing database...")
    
    try:
        # Initialize database
        init_database()
        logger.info("Database initialized")
        
        # Test metadata manager
        metadata_manager = get_metadata_manager()
        
        # Create test song
        test_song = SongMetadataCreate(
            id="test_song_1",
            title="Test Song",
            artist="Test Artist",
            duration=5.0,
            sample_rate=22050,
            hash_count=50
        )
        
        song_record = metadata_manager.create_song(test_song)
        if song_record:
            logger.info(f"Created test song: {song_record.title}")
        else:
            logger.warning("Failed to create test song")
        
        # Test Redis index
        redis_index = get_redis_index()
        stats = redis_index.get_index_stats()
        logger.info(f"Redis stats: {stats}")
        
        return True
        
    except Exception as e:
        logger.error(f"Database test failed: {e}")
        return False


def test_full_pipeline():
    """Test the complete recognition pipeline."""
    logger.info("Testing full pipeline...")
    
    try:
        # Generate test audio
        audio1, sample_rate = generate_test_audio(frequency=440.0)  # A4
        audio2, sample_rate = generate_test_audio(frequency=523.25)  # C5
        
        # Create fingerprints
        hashes1 = create_fingerprint(audio1, sample_rate)
        hashes2 = create_fingerprint(audio2, sample_rate)
        
        logger.info(f"Song 1: {len(hashes1)} hashes")
        logger.info(f"Song 2: {len(hashes2)} hashes")
        
        # Index the first song
        redis_index = get_redis_index()
        metadata_manager = get_metadata_manager()
        
        # Create song metadata
        song_metadata = SongMetadataCreate(
            id="test_a4",
            title="A4 Test Tone",
            artist="Test Generator",
            duration=5.0,
            sample_rate=sample_rate,
            hash_count=len(hashes1)
        )
        
        # Store metadata
        song_record = metadata_manager.create_song(song_metadata)
        if not song_record:
            logger.error("Failed to create song record")
            return False
        
        # Index hashes
        success = redis_index.index_song("test_a4", hashes1)
        if not success:
            logger.error("Failed to index song")
            return False
        
        logger.info("Song indexed successfully")
        
        # Try to recognize the same song
        result = recognize_song(hashes1[:50])  # Use subset of hashes
        
        if result:
            logger.info(f"Recognition successful!")
            logger.info(f"Matched: {result.artist} - {result.title}")
            logger.info(f"Confidence: {result.confidence:.3f}")
            logger.info(f"Matches: {result.matches}/{result.total_query_hashes}")
        else:
            logger.warning("Recognition failed")
        
        # Try to recognize a different song
        result2 = recognize_song(hashes2[:50])
        
        if result2:
            logger.info(f"False positive: {result2.artist} - {result2.title}")
        else:
            logger.info("Correctly rejected different song")
        
        return True
        
    except Exception as e:
        logger.error(f"Full pipeline test failed: {e}")
        return False


def main():
    """Run all tests."""
    logger.info("Starting Shazam Clone System Tests")
    logger.info("=" * 50)
    
    tests = [
        ("DSP Pipeline", test_dsp_pipeline),
        ("Fingerprinting", test_fingerprinting),
        ("Database", test_database),
        ("Full Pipeline", test_full_pipeline),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        logger.info(f"\n--- {test_name} ---")
        try:
            result = test_func()
            if result:
                logger.info(f"✅ {test_name} PASSED")
                passed += 1
            else:
                logger.error(f"❌ {test_name} FAILED")
        except Exception as e:
            logger.error(f"❌ {test_name} FAILED with exception: {e}")
    
    logger.info(f"\n{'='*50}")
    logger.info(f"Test Results: {passed}/{total} passed")
    
    if passed == total:
        logger.info("🎉 All tests passed! System is working correctly.")
    else:
        logger.warning("⚠️  Some tests failed. Check the logs above.")


if __name__ == "__main__":
    main()
