from pymongo import MongoClient, ASCENDING  # MongoDB utilities: MongoClient - Main MongoDB connection class. Used to connect Python to MongoDB server
from pymongo.errors import OperationFailure # MongoDB exception type, used for handling index creation failures
from src.config.settings import Config      # Imports application settings

# This file is responsible for connecting your application to MongoDB and Preparing MongoDB for fast querying
# This file connects to MongoDB, Selects database and creates indexes for performance

client = MongoClient(Config.MONGO_URI) # Creates connection to MongoDB server, MongoClient = Connection to Mongo Server
db = client[Config.MONGO_DB]           # Selects database from Mongo server.

# Helper function for safely creating indexes. 
def _safe_create_index(collection, keys, **kwargs):
    try:
        collection.create_index(keys, **kwargs) # Attempts index creation, With index - Mongo jumps directly to matching records and With index Mongo Scans every document
    except OperationFailure:
        try:
            collection.drop_indexes()           # If old/conflicting indexes exist, Delete old indexes and then recreate properly - Remove old and Recreate new
            collection.create_index(keys, **kwargs)
        except Exception as e:                  # If recreation also fails, Skip safely instead of crashing app. Good resilience strategy
            print("Index setup skipped for {}: {}".format(collection.name, str(e)))

 
def setup_indexes(): # Main function responsible for all Mongo indexes
    _safe_create_index(db.employees, [("employeeCode", ASCENDING)], unique=True)                             # Employee code index
    _safe_create_index(db.employees, [("email", ASCENDING)], unique=True)                                    # Email index
    db.employees.create_index([("department", ASCENDING), ("status", ASCENDING)])                            # Compound Index
    db.employees.create_index([("joiningDate", ASCENDING)])                                                  # Joining Date index
    _safe_create_index(db.employee_groups, [("employeeId", ASCENDING), ("groupId", ASCENDING)], unique=True) # Employee groups index
    _safe_create_index(db.groups, [("groupCode", ASCENDING)], unique=True)                                   # Group code index
