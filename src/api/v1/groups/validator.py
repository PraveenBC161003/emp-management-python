from typing import Optional, Tuple
from src.models.group_model import VALID_GROUP_TYPES, VALID_GROUP_STATUSES

REQUIRED_FIELDS = ["groupCode", "name", "type"]


class GroupValidator:

    @classmethod
    def validate_create(cls, data: dict) -> Tuple[bool, Optional[str]]:
        for field in REQUIRED_FIELDS:
            val = data.get(field)
            if not val or (isinstance(val, str) and not val.strip()):
                return False, "{} is required".format(field)

        if data["type"] not in VALID_GROUP_TYPES:
            return False, "type must be one of: {}".format(", ".join(VALID_GROUP_TYPES))

        if "status" in data and data["status"] not in VALID_GROUP_STATUSES:
            return False, "status must be one of: {}".format(", ".join(VALID_GROUP_STATUSES))

        return True, None

    @classmethod
    def validate_update(cls, data: dict) -> Tuple[bool, Optional[str]]:
        if not data:
            return False, "Request body must not be empty"

        allowed = {"name", "description", "type", "status"}
        for key in data:
            if key not in allowed:
                return False, "Unknown field: {}".format(key)

        if "type" in data and data["type"] not in VALID_GROUP_TYPES:
            return False, "type must be one of: {}".format(", ".join(VALID_GROUP_TYPES))

        if "status" in data and data["status"] not in VALID_GROUP_STATUSES:
            return False, "status must be one of: {}".format(", ".join(VALID_GROUP_STATUSES))

        return True, None
