import redis # In memory key-value database. Very fast because data stays in RAM
from src.config.settings import Config

# This file is responsible for Creating and managing Redis cache connection. Very important scalability component in backend engineering
# Creates Redis connection, Reuses shared Redis client, Verifies Redis availability and Gracefully handles Redis failure

_redis_client = None # Global variable storing Redis connection


def get_redis():
    global _redis_client  # Without global, Python creates a local variable, But with global Function modifies shared global variable, 
                          # This allows _redis_client to persist across entire application lifecycle

    if _redis_client is not None:
        return _redis_client
    try:
        client = redis.Redis(
            host=Config.REDIS_HOST,
            port=Config.REDIS_PORT,
            db=Config.REDIS_DB,
            decode_responses=True,
            socket_connect_timeout=2
        )
        client.ping()          # Checks whether Redis server is alive
        _redis_client = client # Stores redis client globally
        print("✅ Redis connected")
    except Exception as e:
        print(f"⚠️  Redis unavailable (caching disabled): {e}")
        _redis_client = None
    return _redis_client
