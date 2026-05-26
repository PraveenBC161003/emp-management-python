from datetime import datetime, timezone
from bson import ObjectId


class EmployeeGroupModel:

    @staticmethod
    def mapping_schema(employee_id: str, group_id: str) -> dict:
        return {
            "employeeId": ObjectId(employee_id),
            "groupId": ObjectId(group_id),
            "assignedAt": datetime.now(timezone.utc),
        }
