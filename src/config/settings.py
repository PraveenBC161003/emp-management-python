from pathlib import Path
from dotenv import load_dotenv
import os

# This file is responsible for Loading all application settings, Most important backend concepts in enterprise systems
# This file controls the Application Configuration Management
# This file separates Code from Environment Settings 

BASE_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BASE_DIR / ".env")


class Config: # Creates centralized configuration class. This stores all backend settings
    APP_NAME = os.getenv("APP_NAME", "EmployeeManagement")
    DEBUG = os.getenv("DEBUG", "False") == "True"
    PORT = int(os.getenv("PORT", 5000))

    MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/") # Stores MongoDB connection URL - Connect MongoDB running locally
    MONGO_DB = os.getenv("MONGO_DB", "employee_db")                  # Database name. Mongo server can contain many databases

    REDIS_HOST = os.getenv("REDIS_HOST", "localhost") # Redis server location
    REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))   # Default redis port 6379
    REDIS_DB = int(os.getenv("REDIS_DB", 0))          # Redis supports multiple logical databases
    REDIS_TTL = int(os.getenv("REDIS_TTL", 300))      # TTL = Time to Live - Controls cache expiration time. After that cache automatically expires.
