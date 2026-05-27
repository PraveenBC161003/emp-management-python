import re
from typing import Optional, Tuple, Dict, Any
from datetime import datetime

from src.models.employee_model import VALID_STATUSES
from src.repositories.employee_repository import EmployeeRepository

REQUIRED_FIELDS = [
    "employeeCode", "firstName", "lastName", "email",
    "designation", "department", "status", "joiningDate"
]

EMAIL_RE = re.compile(r'^[\w\.\+\-]+@[\w\-]+\.[a-zA-Z]{2,}$')
PHONE_RE = re.compile(r'^\+?[0-9]{7,15}$')

VALID_SORT_FIELDS = {"joiningDate", "firstName", "lastName", "createdAt", "department"}
VALID_SORT_ORDERS = {"asc", "desc"}


class EmployeeValidator:

    @classmethod
    def validate_create(cls, data: dict) -> Tuple[bool, Optional[str]]:
        """Full validation for employee creation."""
        for field in REQUIRED_FIELDS:
            val = data.get(field)
            if not val or (isinstance(val, str) and not val.strip()):
                return False, "{} is required".format(field)

        if not EMAIL_RE.match(data["email"]): # dictionary indexing
            return False, "Invalid email format"

        if data["status"] not in VALID_STATUSES:
            return False, "status must be one of: {}".format(", ".join(VALID_STATUSES))

        try:
            datetime.fromisoformat(str(data["joiningDate"]))
        except (ValueError, TypeError):
            return False, "joiningDate must be a valid ISO date (e.g. 2026-01-15)"

        phone = data.get("phone")
        if phone and not PHONE_RE.match(str(phone)):
            return False, "phone must be 7-15 digits, optionally prefixed with +"

        if EmployeeRepository.get_by_employee_code(data["employeeCode"]):
            return False, "employeeCode already exists"

        if EmployeeRepository.get_by_email(data["email"]):
            return False, "email already exists"

        return True, None

    @classmethod
    def validate_update(cls, data: dict) -> Tuple[bool, Optional[str]]:
        """Validation for partial update — all fields optional."""
        if not data:
            return False, "Request body must not be empty"

        allowed = {
            "firstName", "lastName", "email", "phone",
            "designation", "department", "status", "joiningDate"
        }
        for key in data:
            if key not in allowed:
                return False, "Unknown field: {}".format(key)

        if "email" in data and not EMAIL_RE.match(data["email"]):
            return False, "Invalid email format"

        if "status" in data and data["status"] not in VALID_STATUSES:
            return False, "status must be one of: {}".format(", ".join(VALID_STATUSES))

        if "joiningDate" in data:
            try:
                datetime.fromisoformat(str(data["joiningDate"]))
            except (ValueError, TypeError):
                return False, "joiningDate must be a valid ISO date"

        if "phone" in data and data["phone"]:
            if not PHONE_RE.match(str(data["phone"])):
                return False, "phone must be 7-15 digits, optionally prefixed with +"

        return True, None

    @classmethod
    def validate_list_query(cls, args: dict) -> Tuple[bool, Optional[str], dict]:
        """Parse and validate query params for GET /employees."""
        errors = []

        try:
            page = int(args.get("page", 1))
            if page < 1:
                raise ValueError
        except ValueError:
            page = 1
            errors.append("page must be a positive integer")

        try:
            limit = int(args.get("limit", 10))
            if not (1 <= limit <= 100):
                raise ValueError
        except ValueError:
            limit = 10
            errors.append("limit must be between 1 and 100")

        sort_by = args.get("sortBy", "createdAt")
        if sort_by not in VALID_SORT_FIELDS:
            sort_by = "createdAt"

        sort_order = args.get("sortOrder", "desc")
        if sort_order not in VALID_SORT_ORDERS:
            sort_order = "desc"

        status = args.get("status")
        if status and status not in VALID_STATUSES:
            errors.append("status must be one of: {}".format(", ".join(VALID_STATUSES)))
            status = None

        department = args.get("department")

        if errors:
            return False, "; ".join(errors), {}

        return True, None, {
            "page": page,
            "limit": limit,
            "sort_by": sort_by,
            "sort_order": sort_order,
            "status": status,
            "department": department,
        }

    @classmethod
    def validate_date_range(cls, args: dict) -> Tuple[bool, Optional[str], dict]:
        """Validate ?from=&to= date range params."""
        from_str = args.get("from")
        to_str = args.get("to")

        if not from_str:
            return False, "'from' date is required", {}
        if not to_str:
            return False, "'to' date is required", {}

        try:
            from_date = datetime.fromisoformat(from_str)
        except ValueError:
            return False, "'from' must be a valid ISO date (e.g. 2026-01-01)", {}

        try:
            to_date = datetime.fromisoformat(to_str)
        except ValueError:
            return False, "'to' must be a valid ISO date (e.g. 2026-03-31)", {}

        if to_date < from_date:
            return False, "'to' must be greater than or equal to 'from'", {}

        return True, None, {"from_date": from_date, "to_date": to_date}

    @classmethod
    def validate_create_and_assign(cls, data: dict) -> Tuple[bool, Optional[str]]:
        """Validate the create-and-assign-group payload."""
        if not isinstance(data.get("employee"), dict):
            return False, "'employee' object is required"

        if not data.get("groupId"):
            return False, "'groupId' is required"

        return cls.validate_create(data["employee"])
