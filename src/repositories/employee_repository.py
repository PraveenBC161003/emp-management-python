# This file is Database access layer, MongoDB execution layer. Backend architecture file
# This file's only responsibility is only interact with MongoDB 
# This file's only job is to execute database operations

from typing import Optional, Tuple, List
from bson import ObjectId
from bson.errors import InvalidId
from pymongo import ASCENDING, DESCENDING

from src.config.mongo import db

class EmployeeRepository: # This class groups all employee database operations together

    col = db.employees # This connects the repository to employees collection in MongoDB

    # Serialization - Converting Mongo document into API friendly format (ObjectID into String)
    @staticmethod
    def _serialize(emp: dict) -> dict: 
        if emp:
            emp["_id"] = str(emp["_id"])
        return emp

    # Basic CRUD
    @classmethod
    def create(cls, data: dict): # Creates new employee document in MongoDB
        return cls.col.insert_one(data)

    @classmethod
    def get_by_id(cls, employee_id: str) -> Optional[dict]: # Finds employee using Mongo _id.
        # String ID ->  Converted to ObjectId -> MongoDB find_one() -> Serialized response returned
        try:
            doc = cls.col.find_one({"_id": ObjectId(employee_id)})
            return cls._serialize(doc)
        except (InvalidId, Exception):
            return None

    @classmethod
    def get_by_employee_code(cls, code: str) -> Optional[dict]: # Finds employee using employeeCode
        doc = cls.col.find_one({"employeeCode": code})
        return cls._serialize(doc)

    @classmethod
    def get_by_email(cls, email: str) -> Optional[dict]: # Finds employee using email. Converts email to lowercase for consistency.
        doc = cls.col.find_one({"email": email.lower()})
        return cls._serialize(doc)

    @classmethod
    def update(cls, employee_id: str, data: dict): # Updates employee document
        try:
            return cls.col.update_one(
                {"_id": ObjectId(employee_id)},
                {"$set": data}
            )
        except InvalidId:
            return None

    @classmethod
    def delete(cls, employee_id: str): # Deletes employee document using _id.
        try:
            return cls.col.delete_one({"_id": ObjectId(employee_id)})
        except InvalidId:
            return None

    # Query 1: Paginated list with filtering and sorting

    @classmethod
    def get_list( # Employee listing API query, This supports pagination, filtering, sorting
        cls,
        page: int = 1,
        limit: int = 10,
        sort_by: str = "createdAt",
        sort_order: str = "desc",
        status: str = None,
        department: str = None,
    ) -> Tuple[List[dict], int]:
        # Returns (employees, total_count)
        query = {}
        if status:
            query["status"] = status
        if department:
            query["department"] = department

        direction = DESCENDING if sort_order == "desc" else ASCENDING
        skip = (page - 1) * limit

        cursor = (
            cls.col
            .find(query)
            .sort(sort_by, direction)
            .skip(skip)
            .limit(limit)
        )
        employees = [cls._serialize(e) for e in cursor]
        total = cls.col.count_documents(query)
        return employees, total

    # Query 2: Employee with groups via $lookup

    @classmethod
    def get_by_id_with_groups(cls, employee_id: str) -> Optional[dict]: # This is an Aggregation query and it's purpose is to Fetch employee along with assigned groups
        try:
            oid = ObjectId(employee_id)
        except (InvalidId, Exception):
            return None

        pipeline = [
            {"$match": {"_id": oid}},
            {
                "$lookup": { # JOIN 
                    "from": "employee_groups",
                    "localField": "_id",
                    "foreignField": "employeeId",
                    "as": "employeeGroups",
                }
            },
            {
                "$lookup": {
                    "from": "groups",
                    "localField": "employeeGroups.groupId",
                    "foreignField": "_id",
                    "as": "groups",
                }
            },
            {
                "$project": {
                    "employeeCode": 1,
                    "firstName": 1,
                    "lastName": 1,
                    "email": 1,
                    "phone": 1,
                    "designation": 1,
                    "department": 1,
                    "status": 1,
                    "joiningDate": 1,
                    "createdAt": 1,
                    "updatedAt": 1,
                    "groups": {
                        "$map": {
                            "input": "$groups",
                            "as": "g",
                            "in": {
                                "_id": {"$toString": "$$g._id"},
                                "groupCode": "$$g.groupCode",
                                "name": "$$g.name",
                                "type": "$$g.type",
                                "status": "$$g.status",
                            },
                        }
                    },
                }
            },
        ]

        results = list(cls.col.aggregate(pipeline))
        if not results:
            return None
        doc = results[0]
        doc["_id"] = str(doc["_id"])
        return doc

    # Query 3: Department-wise employee count

    @classmethod
    def get_department_count(cls) -> List[dict]:
        pipeline = [
            {"$group": {"_id": "$department", "employeeCount": {"$sum": 1}}},
            {"$project": {"_id": 0, "department": "$_id", "employeeCount": 1}},
            {"$sort": {"employeeCount": DESCENDING}},
        ]
        return list(cls.col.aggregate(pipeline))

    # Query 4: Employees by joining date range

    @classmethod
    def get_by_joining_date_range(cls, from_date, to_date) -> List[dict]:
        query = {
            "joiningDate": {
                "$gte": from_date,
                "$lte": to_date,
            }
        }
        cursor = cls.col.find(query).sort("joiningDate", ASCENDING)
        return [cls._serialize(e) for e in cursor]
