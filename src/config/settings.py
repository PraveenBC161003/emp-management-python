# This file is responsible for loading application configuration. The central configuration manager of the backend
# Centralizes all the configs into One place

from pathlib import Path
from dotenv import load_dotenv
import os

BASE_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BASE_DIR / ".env")

# To group all configuration values into one structured object (Centralized Configuration Container)
class Config: 
    APP_NAME = os.getenv("APP_NAME", "EmployeeManagement")
    DEBUG = os.getenv("DEBUG", "False") == "True"
    PORT = int(os.getenv("PORT", 5000))

    MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")  # MongoDB Connection URL (Address of the MongoDB server)
    MONGO_DB = os.getenv("MONGO_DB", "employee_db")                

    REDIS_HOST = os.getenv("REDIS_HOST", "localhost") 
    REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))   
    REDIS_DB = int(os.getenv("REDIS_DB", 0))          
    REDIS_TTL = int(os.getenv("REDIS_TTL", 300)) 


# Redis - Extremely fast in memory data storage most commonly used for caching. This is used to avoid repeatedly hitting MongoDB