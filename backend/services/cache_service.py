"""
Cache Service - Redis caching for API responses
Production-ready caching for ARS Nepal TikTok clone app
"""

import os
import json
import logging
from datetime import datetime, timedelta
from functools import wraps

logger = logging.getLogger(__name__)

# Try to import Redis
try:
    import redis

    REDIS_AVAILABLE = True
except ImportError:
    REDIS_AVAILABLE = False
    logger.warning("redis not installed. Using in-memory fallback.")


class CacheService:
    """
    Cache service with Redis backend and in-memory fallback
    Provides caching for video feed, user profiles, trending, etc.
    """

    _instance = None

    # Default TTL values (in seconds)
    DEFAULT_TTL = {
        "video_feed": 30,
        "trending": 300,  # 5 minutes
        "user_profile": 60,  # 1 minute
        "hashtag": 120,  # 2 minutes
        "sound": 300,  # 5 minutes
        "dashboard": 60,  # 1 minute
        "video_detail": 30,
    }

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return

        self._initialized = True
        self._init_redis()

    def _init_redis(self):
        """Initialize Redis connection"""
        self.redis_client = None
        self.use_redis = False
        self.in_memory_cache = {}  # Fallback in-memory cache

        if not REDIS_AVAILABLE:
            logger.info("Redis not available, using in-memory cache")
            return

        try:
            redis_url = os.getenv("REDIS_URL", "redis://localhost:6379")
            self.redis_client = redis.from_url(redis_url, decode_responses=True)

            # Test connection
            self.redis_client.ping()
            self.use_redis = True
            logger.info("Redis cache initialized")

        except Exception as e:
            logger.warning(f"Redis connection failed: {str(e)}. Using in-memory cache.")
            self.use_redis = False

    def _get_cache_key(self, prefix, identifier):
        """Generate cache key"""
        return f"ars:{prefix}:{identifier}"

    # ==================== BASIC OPERATIONS ====================

    def get(self, key):
        """Get value from cache"""
        try:
            if self.use_redis:
                value = self.redis_client.get(key)
                if value:
                    return json.loads(value)
                return None
            else:
                # In-memory fallback
                if key in self.in_memory_cache:
                    item = self.in_memory_cache[key]
                    if item["expires"] > datetime.now().timestamp():
                        return item["value"]
                    else:
                        del self.in_memory_cache[key]
                return None

        except Exception as e:
            logger.error(f"Cache get error: {str(e)}")
            return None

    def set(self, key, value, ttl_seconds=60):
        """Set value in cache with TTL"""
        try:
            if self.use_redis:
                self.redis_client.setex(key, ttl_seconds, json.dumps(value))
            else:
                # In-memory fallback
                self.in_memory_cache[key] = {
                    "value": value,
                    "expires": datetime.now().timestamp() + ttl_seconds,
                }
            return True

        except Exception as e:
            logger.error(f"Cache set error: {str(e)}")
            return False

    def delete(self, key):
        """Delete key from cache"""
        try:
            if self.use_redis:
                self.redis_client.delete(key)
            else:
                if key in self.in_memory_cache:
                    del self.in_memory_cache[key]
            return True

        except Exception as e:
            logger.error(f"Cache delete error: {str(e)}")
            return False

    def delete_pattern(self, pattern):
        """Delete all keys matching pattern"""
        try:
            if self.use_redis:
                keys = self.redis_client.keys(pattern)
                if keys:
                    self.redis_client.delete(*keys)
                return len(keys)
            else:
                # In-memory fallback
                count = 0
                keys_to_delete = [
                    k
                    for k in self.in_memory_cache.keys()
                    if pattern.replace("*", "") in k
                ]
                for k in keys_to_delete:
                    del self.in_memory_cache[k]
                    count += 1
                return count

        except Exception as e:
            logger.error(f"Cache delete pattern error: {str(e)}")
            return 0

    def get_or_set(self, key, fetch_function, ttl_seconds=60):
        """Get from cache or fetch and set"""
        # Try to get from cache
        cached = self.get(key)
        if cached is not None:
            return cached

        # Fetch from source
        try:
            value = fetch_function()
            if value is not None:
                self.set(key, value, ttl_seconds)
            return value

        except Exception as e:
            logger.error(f"Get or set fetch error: {str(e)}")
            return None

    # ==================== NAMED CACHE OPERATIONS ====================

    def get_video_feed(self, page=1, limit=20):
        """Get cached video feed"""
        key = self._get_cache_key("feed", f"page_{page}_limit_{limit}")
        return self.get(key)

    def set_video_feed(self, videos, page=1, limit=20):
        """Cache video feed"""
        key = self._get_cache_key("feed", f"page_{page}_limit_{limit}")
        return self.set(key, videos, self.DEFAULT_TTL["video_feed"])

    def invalidate_video_feed(self):
        """Invalidate all video feed caches"""
        return self.delete_pattern("ars:feed:*")

    def get_trending(self):
        """Get cached trending videos"""
        key = self._get_cache_key("trending", "main")
        return self.get(key)

    def set_trending(self, videos):
        """Cache trending videos"""
        key = self._get_cache_key("trending", "main")
        return self.set(key, videos, self.DEFAULT_TTL["trending"])

    def invalidate_trending(self):
        """Invalidate trending cache"""
        return self.delete_pattern("ars:trending:*")

    def get_user_profile(self, user_id):
        """Get cached user profile"""
        key = self._get_cache_key("user", str(user_id))
        return self.get(key)

    def set_user_profile(self, user_id, profile):
        """Cache user profile"""
        key = self._get_cache_key("user", str(user_id))
        return self.set(key, profile, self.DEFAULT_TTL["user_profile"])

    def invalidate_user(self, user_id):
        """Invalidate user cache"""
        key = self._get_cache_key("user", str(user_id))
        return self.delete(key)

    def get_hashtag(self, hashtag_id):
        """Get cached hashtag data"""
        key = self._get_cache_key("hashtag", str(hashtag_id))
        return self.get(key)

    def set_hashtag(self, hashtag_id, data):
        """Cache hashtag data"""
        key = self._get_cache_key("hashtag", str(hashtag_id))
        return self.set(key, data, self.DEFAULT_TTL["hashtag"])

    def invalidate_hashtag(self, hashtag_id):
        """Invalidate hashtag cache"""
        key = self._get_cache_key("hashtag", str(hashtag_id))
        return self.delete(key)

    def get_sound(self, sound_id):
        """Get cached sound data"""
        key = self._get_cache_key("sound", str(sound_id))
        return self.get(key)

    def set_sound(self, sound_id, data):
        """Cache sound data"""
        key = self._get_cache_key("sound", str(sound_id))
        return self.set(key, data, self.DEFAULT_TTL["sound"])

    def get_dashboard_stats(self):
        """Get cached dashboard stats"""
        key = self._get_cache_key("dashboard", "stats")
        return self.get(key)

    def set_dashboard_stats(self, stats):
        """Cache dashboard stats"""
        key = self._get_cache_key("dashboard", "stats")
        return self.set(key, stats, self.DEFAULT_TTL["dashboard"])

    def invalidate_dashboard(self):
        """Invalidate dashboard cache"""
        return self.delete_pattern("ars:dashboard:*")

    # ==================== CACHE DECORATOR ====================

    def cached(self, key_prefix, ttl_seconds=60):
        """Decorator for caching function results"""

        def decorator(f):
            @wraps(f)
            def wrapper(*args, **kwargs):
                # Generate cache key from function name and arguments
                cache_key = self._get_cache_key(
                    key_prefix, f"{f.__name__}:{str(args)}:{str(kwargs)}"
                )

                # Try to get from cache
                cached_value = self.get(cache_key)
                if cached_value is not None:
                    return cached_value

                # Execute function
                result = f(*args, **kwargs)

                # Cache result
                if result is not None:
                    self.set(cache_key, result, ttl_seconds)

                return result

            return wrapper

        return decorator

    # ==================== UTILITY METHODS ====================

    def clear_all(self):
        """Clear all cache"""
        try:
            if self.use_redis:
                self.redis_client.flushdb()
            else:
                self.in_memory_cache.clear()
            logger.info("Cache cleared")
            return True
        except Exception as e:
            logger.error(f"Clear cache error: {str(e)}")
            return False

    def get_stats(self):
        """Get cache statistics"""
        try:
            if self.use_redis:
                info = self.redis_client.info("memory")
                return {
                    "backend": "redis",
                    "used_memory": info.get("used_memory_human", "unknown"),
                    "connected": True,
                }
            else:
                return {
                    "backend": "memory",
                    "keys": len(self.in_memory_cache),
                    "connected": False,
                }
        except Exception as e:
            return {"error": str(e)}

    def health_check(self):
        """Check cache health"""
        try:
            if self.use_redis:
                self.redis_client.ping()
                return {"status": "healthy", "backend": "redis"}
            else:
                return {"status": "healthy", "backend": "memory"}
        except Exception as e:
            return {"status": "unhealthy", "error": str(e)}


# Singleton instance
cache_service = CacheService()
