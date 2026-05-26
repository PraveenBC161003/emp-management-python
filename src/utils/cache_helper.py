import json
from src.config.redis_client import get_redis
from src.config.settings import Config


def get_cache(key: str):
    """Return parsed cached value or None."""
    client = get_redis()
    if not client:
        return None
    try:
        data = client.get(key)
        return json.loads(data) if data else None
    except Exception as e:
        print(f"Cache GET error: {e}")
        return None


def set_cache(key: str, value, ttl: int = None):
    """Store value in cache with TTL (seconds)."""
    client = get_redis()
    if not client:
        return
    try:
        ttl = ttl or Config.REDIS_TTL
        client.setex(key, ttl, json.dumps(value, default=str))
    except Exception as e:
        print(f"Cache SET error: {e}")


def delete_cache(key: str):
    """Delete a specific cache key."""
    client = get_redis()
    if not client:
        return
    try:
        client.delete(key)
    except Exception as e:
        print(f"Cache DEL error: {e}")


def delete_cache_by_pattern(pattern: str):
    """Delete all keys matching a pattern (SCAN-based, safe)."""
    client = get_redis()
    if not client:
        return
    try:
        cursor = 0
        while True:
            cursor, keys = client.scan(cursor=cursor, match=pattern, count=100)
            if keys:
                client.delete(*keys)
            if cursor == 0:
                break
    except Exception as e:
        print(f"Cache SCAN/DEL error: {e}")
