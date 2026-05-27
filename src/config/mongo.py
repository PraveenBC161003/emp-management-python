# This file is responsible for MongoDB Infrastructure Setup
# This does two major things, 1. Connects backend to MongoDB and 2. Creates MongoDB indexes

from pymongo import MongoClient, ASCENDING  # MongoDB Tools
from pymongo.errors import OperationFailure # MongoDB Exception - Handling index creation failures safely
from src.config.settings import Config     


client = MongoClient(Config.MONGO_URI)  # Creates connection to MongoDB server
db = client[Config.MONGO_DB]            # Selects database inside MongoDB server, db represents the selected Mongo database object

def _safe_create_index(collection, keys, **kwargs): # Private helper function used to safely create MongoDB indexes
    # collection - Mongo collection: Where index should be created
    # keys - List of fields: Which fields should be indexed
    # **kwargs - Extra options: Additional index settings, Can accept different arguments. Very dynamic

    try:
        collection.create_index(keys, **kwargs)  # Attempts to create MongoDB index
        # We use indexes to make MongoDB queries fast and efficient
    except OperationFailure:
        try:
            collection.drop_indexes()          
            collection.create_index(keys, **kwargs)
        except Exception as e:                 
            print("Index setup skipped for {}: {}".format(collection.name, str(e)))

 
def setup_indexes(): # Main function responsible for all Mongo indexes
    _safe_create_index(db.employees, [("employeeCode", ASCENDING)], unique=True)                             
    _safe_create_index(db.employees, [("email", ASCENDING)], unique=True)                                    
    db.employees.create_index([("department", ASCENDING), ("status", ASCENDING)])                          
    db.employees.create_index([("joiningDate", ASCENDING)])                                                  
    _safe_create_index(db.employee_groups, [("employeeId", ASCENDING), ("groupId", ASCENDING)], unique=True) 
    _safe_create_index(db.groups, [("groupCode", ASCENDING)], unique=True)                                   
