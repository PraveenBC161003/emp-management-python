from datetime import datetime, timezone

VALID_GROUP_TYPES = ["DEPARTMENT", "PROJECT", "ACCESS", "CUSTOM"]
VALID_GROUP_STATUSES = ["ACTIVE", "INACTIVE", "ARCHIVED"]


class GroupModel:

    @staticmethod
    def group_schema(data: dict) -> dict:
        now = datetime.now(timezone.utc)
        return {
            "groupCode": data["groupCode"].strip(), 
            "name": data["name"].strip(),
            "description": data.get("description"),
            "type": data["type"],
            "status": data.get("status", "ACTIVE"),
            "createdAt": now,
            "updatedAt": now,
        }

    @staticmethod
    def update_schema(data: dict) -> dict:
        allowed = {"name", "description", "type", "status"}
        update = {k: v for k, v in data.items() if k in allowed and v is not None}
        update["updatedAt"] = datetime.now(timezone.utc)
        return update
