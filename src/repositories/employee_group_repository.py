from bson import ObjectId
from bson.errors import InvalidId
from pymongo import ASCENDING

from src.config.mongo import db


class EmployeeGroupRepository: # Central employee database access, To group all employee DB operations together.

    col = db.employee_groups # Creates reusable Mongo collection reference.


    # Serialization - Converting Mongo document into API friendly format
    @staticmethod # Pure helper function - does not use cls, does not use self
    def _serialize(doc: dict) -> dict:
        if doc:
            doc["_id"] = str(doc["_id"])
        return doc
    
    @classmethod
    def assign(cls, mapping: dict): # Upsert so re-assigning is idempotent
        return cls.col.update_one(
            {
                "employeeId": mapping["employeeId"],
                "groupId": mapping["groupId"],
            },
            {"$set": mapping},
            upsert=True,
        )

    @classmethod
    def remove(cls, employee_id: str, group_id: str):
        try:
            return cls.col.delete_one({
                "employeeId": ObjectId(employee_id),
                "groupId": ObjectId(group_id),
            })
        except (InvalidId, Exception):
            return None

    @classmethod
    def get_groups_for_employee(cls, employee_id: str) -> list: # Return group details for all groups an employee belongs to
        try:
            oid = ObjectId(employee_id)
        except (InvalidId, Exception):
            return []

        pipeline = [
            {"$match": {"employeeId": oid}},
            {
                "$lookup": {
                    "from": "groups",
                    "localField": "groupId",
                    "foreignField": "_id",
                    "as": "group",
                }
            },
            {"$unwind": "$group"},
            {
                "$project": {
                    "_id": {"$toString": "$group._id"},
                    "groupCode": "$group.groupCode",
                    "name": "$group.name",
                    "description": "$group.description",
                    "type": "$group.type",
                    "status": "$group.status",
                    "assignedAt": 1,
                }
            },
        ]
        return list(cls.col.aggregate(pipeline))

    @classmethod
    def delete_by_employee(cls, employee_id: str):
        try:
            return cls.col.delete_many({"employeeId": ObjectId(employee_id)})
        except (InvalidId, Exception):
            return None

    @classmethod
    def delete_by_group(cls, group_id: str):
        try:
            return cls.col.delete_many({"groupId": ObjectId(group_id)})
        except (InvalidId, Exception):
            return None
