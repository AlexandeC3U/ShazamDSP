"""Redis-based index for audio fingerprint storage and retrieval."""

import redis
import json
import logging
from typing import List, Dict, Tuple, Optional, Set
from dataclasses import asdict
from fingerprinting.hash import AudioHash
from utils.config import settings, get_redis_url

logger = logging.getLogger(__name__)


class RedisIndex:
    """Redis-based storage for audio fingerprint hashes."""
    
    def __init__(self, redis_url: str = None, connection_pool_size: int = 10):
        """
        Initialize Redis index.
        
        Args:
            redis_url: Redis connection URL
            connection_pool_size: Size of connection pool
        """
        if redis_url is None:
            redis_url = get_redis_url()
        
        # Create connection pool
        self.pool = redis.ConnectionPool.from_url(
            redis_url,
            max_connections=connection_pool_size,
            decode_responses=True
        )
        self.redis_client = redis.Redis(connection_pool=self.pool)
        
        # Test connection
        try:
            self.redis_client.ping()
            logger.info("Successfully connected to Redis")
        except redis.ConnectionError as e:
            logger.error(f"Failed to connect to Redis: {e}")
            raise
    
    def _get_hash_key(self, hash_value: int) -> str:
        """Generate Redis key for a hash value."""
        return f"hash:{hash_value:08x}"
    
    def _get_song_key(self, song_id: str) -> str:
        """Generate Redis key for song metadata."""
        return f"song:{song_id}"
    
    def _get_song_hashes_key(self, song_id: str) -> str:
        """Generate Redis key for song's hash list."""
        return f"song_hashes:{song_id}"
    
    def index_song(
        self,
        song_id: str,
        hashes: List[AudioHash],
        metadata: Dict = None
    ) -> bool:
        """
        Index a song's fingerprint hashes.
        
        Args:
            song_id: Unique identifier for the song
            hashes: List of AudioHash objects
            metadata: Optional song metadata
            
        Returns:
            True if successful
        """
        try:
            pipe = self.redis_client.pipeline()
            
            # Store each hash with song reference
            for audio_hash in hashes:
                hash_key = self._get_hash_key(audio_hash.hash_value)
                
                # Store hash -> (song_id, time_offset) mapping
                hash_data = {
                    "song_id": song_id,
                    "time_offset": audio_hash.time_offset
                }
                
                # Use Redis lists to handle hash collisions
                pipe.lpush(hash_key, json.dumps(hash_data))
                
                # Set expiration for hash keys (optional, for cleanup)
                # pipe.expire(hash_key, 86400 * 30)  # 30 days
            
            # Store song's hash list for cleanup purposes
            song_hashes_key = self._get_song_hashes_key(song_id)
            hash_values = [h.hash_value for h in hashes]
            if hash_values:
                pipe.delete(song_hashes_key)  # Clear existing
                pipe.lpush(song_hashes_key, *hash_values)
            
            # Store song metadata
            if metadata:
                song_key = self._get_song_key(song_id)
                pipe.hset(song_key, mapping=metadata)
            
            # Execute pipeline
            pipe.execute()
            
            logger.info(f"Indexed {len(hashes)} hashes for song {song_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to index song {song_id}: {e}")
            return False
    
    def query_hashes(
        self,
        hashes: List[AudioHash],
        max_results_per_hash: int = 100
    ) -> Dict[str, List[Tuple[str, float]]]:
        """
        Query the index for matching hashes.
        
        Args:
            hashes: List of query hashes
            max_results_per_hash: Maximum results to return per hash
            
        Returns:
            Dictionary mapping hash_value -> [(song_id, time_offset), ...]
        """
        results = {}
        
        try:
            pipe = self.redis_client.pipeline()
            
            # Prepare batch queries
            for audio_hash in hashes:
                hash_key = self._get_hash_key(audio_hash.hash_value)
                pipe.lrange(hash_key, 0, max_results_per_hash - 1)
            
            # Execute batch query
            responses = pipe.execute()
            
            # Process responses
            for i, audio_hash in enumerate(hashes):
                hash_results = []
                raw_results = responses[i]
                
                for result_json in raw_results:
                    try:
                        result_data = json.loads(result_json)
                        song_id = result_data["song_id"]
                        time_offset = result_data["time_offset"]
                        hash_results.append((song_id, time_offset))
                    except (json.JSONDecodeError, KeyError):
                        continue
                
                if hash_results:
                    results[audio_hash.hash_value] = hash_results
            
            return results
            
        except Exception as e:
            logger.error(f"Failed to query hashes: {e}")
            return {}
    
    def get_song_metadata(self, song_id: str) -> Optional[Dict]:
        """
        Retrieve song metadata.
        
        Args:
            song_id: Song identifier
            
        Returns:
            Dictionary with song metadata or None
        """
        try:
            song_key = self._get_song_key(song_id)
            metadata = self.redis_client.hgetall(song_key)
            return metadata if metadata else None
        except Exception as e:
            logger.error(f"Failed to get metadata for song {song_id}: {e}")
            return None
    
    def delete_song(self, song_id: str) -> bool:
        """
        Remove a song from the index.
        
        Args:
            song_id: Song identifier
            
        Returns:
            True if successful
        """
        try:
            pipe = self.redis_client.pipeline()
            
            # Get song's hashes
            song_hashes_key = self._get_song_hashes_key(song_id)
            hash_values = self.redis_client.lrange(song_hashes_key, 0, -1)
            
            # Remove song references from hash keys
            for hash_value in hash_values:
                hash_key = self._get_hash_key(int(hash_value))
                # Get all entries for this hash
                entries = self.redis_client.lrange(hash_key, 0, -1)
                
                # Remove entries that match this song_id
                for entry_json in entries:
                    try:
                        entry_data = json.loads(entry_json)
                        if entry_data["song_id"] == song_id:
                            pipe.lrem(hash_key, 0, entry_json)
                    except json.JSONDecodeError:
                        continue
            
            # Remove song metadata and hash list
            song_key = self._get_song_key(song_id)
            pipe.delete(song_key)
            pipe.delete(song_hashes_key)
            
            # Execute pipeline
            pipe.execute()
            
            logger.info(f"Deleted song {song_id} from index")
            return True
            
        except Exception as e:
            logger.error(f"Failed to delete song {song_id}: {e}")
            return False
    
    def get_index_stats(self) -> Dict[str, int]:
        """
        Get statistics about the index.
        
        Returns:
            Dictionary with index statistics
        """
        try:
            # Count hash keys
            hash_keys = self.redis_client.keys("hash:*")
            hash_count = len(hash_keys)
            
            # Count song keys
            song_keys = self.redis_client.keys("song:*")
            song_count = len(song_keys)
            
            # Get memory usage
            memory_info = self.redis_client.info("memory")
            memory_used = memory_info.get("used_memory", 0)
            
            return {
                "total_hashes": hash_count,
                "total_songs": song_count,
                "memory_used_bytes": memory_used,
                "memory_used_mb": memory_used / (1024 * 1024)
            }
            
        except Exception as e:
            logger.error(f"Failed to get index stats: {e}")
            return {}
    
    def clear_index(self) -> bool:
        """
        Clear the entire index (use with caution).
        
        Returns:
            True if successful
        """
        try:
            # Delete all hash and song keys
            keys_to_delete = []
            keys_to_delete.extend(self.redis_client.keys("hash:*"))
            keys_to_delete.extend(self.redis_client.keys("song:*"))
            keys_to_delete.extend(self.redis_client.keys("song_hashes:*"))
            
            if keys_to_delete:
                self.redis_client.delete(*keys_to_delete)
            
            logger.info(f"Cleared {len(keys_to_delete)} keys from index")
            return True
            
        except Exception as e:
            logger.error(f"Failed to clear index: {e}")
            return False
    
    def optimize_index(self) -> bool:
        """
        Optimize the index by removing empty hash keys and compacting data.
        
        Returns:
            True if successful
        """
        try:
            empty_keys = []
            hash_keys = self.redis_client.keys("hash:*")
            
            # Find empty hash keys
            for key in hash_keys:
                if self.redis_client.llen(key) == 0:
                    empty_keys.append(key)
            
            # Delete empty keys
            if empty_keys:
                self.redis_client.delete(*empty_keys)
                logger.info(f"Removed {len(empty_keys)} empty hash keys")
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to optimize index: {e}")
            return False
    
    def close(self):
        """Close Redis connection pool."""
        try:
            self.pool.disconnect()
        except Exception as e:
            logger.error(f"Error closing Redis connection: {e}")


# Global Redis index instance
_redis_index = None


def get_redis_index() -> RedisIndex:
    """Get or create global Redis index instance."""
    global _redis_index
    if _redis_index is None:
        _redis_index = RedisIndex()
    return _redis_index
