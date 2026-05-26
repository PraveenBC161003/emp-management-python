from datetime import datetime, timezone


VALID_STATUSES = ["ACTIVE", "INACTIVE", "ON_NOTICE", "TERMINATED"]


class EmployeeModel:

    @staticmethod
    def employee_schema(data: dict) -> dict:
        now = datetime.now(timezone.utc)
        return {
            "employeeCode": data["employeeCode"].strip(),
            "firstName": data["firstName"].strip(),
            "lastName": data["lastName"].strip(),
            "email": data["email"].strip().lower(),
            "phone": data.get("phone"),
            "designation": data["designation"].strip(),
            "department": data["department"].strip(),
            "status": data["status"],
            "joiningDate": datetime.fromisoformat(str(data["joiningDate"])),
            "createdAt": now,
            "updatedAt": now,
        }

    @staticmethod
    def update_schema(data: dict) -> dict:
        """Build an update dict with only the provided fields."""
        allowed = {
            "firstName", "lastName", "email", "phone",
            "designation", "department", "status", "joiningDate"
        }
        update = {}
        for key, value in data.items():
            if key in allowed and value is not None:
                if key == "joiningDate":
                    update[key] = datetime.fromisoformat(str(value))
                elif key == "email":
                    update[key] = value.strip().lower()
                else:
                    update[key] = value
        update["updatedAt"] = datetime.now(timezone.utc)
        return update
