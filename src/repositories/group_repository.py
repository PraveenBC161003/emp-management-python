from typing import Optional, List
from bson import ObjectId
from bson.errors import InvalidId
from pymongo import DESCENDING, ASCENDING

from src.config.mongo import db


class GroupRepository:

    col = db.groups

    @staticmethod
    def _serialize(group: dict) -> dict:
        if group:
            group["_id"] = str(group["_id"])
        return group

    @classmethod
    def create(cls, data: dict):
        return cls.col.insert_one(data)

    @classmethod
    def get_all(cls) -> List[dict]:
        return [cls._serialize(g) for g in cls.col.find().sort("createdAt", DESCENDING)]

    @classmethod
    def get_by_id(cls, group_id: str) -> Optional[dict]:
        try:
            doc = cls.col.find_one({"_id": ObjectId(group_id)})
            return cls._serialize(doc)
        except (InvalidId, Exception):
            return None

    @classmethod
    def get_by_code(cls, code: str) -> Optional[dict]:
        doc = cls.col.find_one({"groupCode": code})
        return cls._serialize(doc)

    @classmethod
    def update(cls, group_id: str, data: dict):
        try:
            return cls.col.update_one({"_id": ObjectId(group_id)}, {"$set": data})
        except InvalidId:
            return None

    @classmethod
    def delete(cls, group_id: str):
        try:
            return cls.col.delete_one({"_id": ObjectId(group_id)})
        except InvalidId:
            return None

    @classmethod
    def get_members(cls, group_id: str) -> List[dict]:
        """Return all employees in a group via $lookup."""
        try:
            oid = ObjectId(group_id)
        except (InvalidId, Exception):
            return []

        pipeline = [
            {"$match": {"groupId": oid}},
            {
                "$lookup": {
                    "from": "employees",
                    "localField": "employeeId",
                    "foreignField": "_id",
                    "as": "employee",
                }
            },
            {"$unwind": "$employee"},
            {
                "$project": {
                    "_id": {"$toString": "$employee._id"},
                    "employeeCode": "$employee.employeeCode",
                    "firstName": "$employee.firstName",
                    "lastName": "$employee.lastName",
                    "email": "$employee.email",
                    "designation": "$employee.designation",
                    "department": "$employee.department",
                    "status": "$employee.status",
                    "assignedAt": 1,
                }
            },
        ]
        return list(db.employee_groups.aggregate(pipeline))
