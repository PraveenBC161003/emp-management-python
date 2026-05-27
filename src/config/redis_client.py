# This file is responsible for Creating and managing Redis connection. This is the Caching Infrastructure Layer.

import redis 
from src.config.settings import Config

_redis_client = None # Global Redis connection holder

def get_redis():
    global _redis_client  # One shared Redis connection across all requests [Global Variable]
                          
    if _redis_client is not None: # Internal private variable
        return _redis_client
    try:
        client = redis.Redis(
            host=Config.REDIS_HOST,
            port=Config.REDIS_PORT,
            db=Config.REDIS_DB,
            decode_responses=True,
            socket_connect_timeout=2
        )
        client.ping()         
        _redis_client = client
        print("✅ Redis connected")
    except Exception as e:
        print(f"⚠️  Redis unavailable (caching disabled): {e}")
        _redis_client = None
    return _redis_client
