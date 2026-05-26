from datetime import datetime, timezone

from pymongo.errors import DuplicateKeyError

from src.config.mongo import db, client
from src.models.employee_model import EmployeeModel
from src.models.employee_group_model import EmployeeGroupModel
from src.repositories.employee_repository import EmployeeRepository
from src.repositories.group_repository import GroupRepository
from src.repositories.employee_group_repository import EmployeeGroupRepository
from src.utils.cache_helper import (
    get_cache, set_cache, delete_cache, delete_cache_by_pattern
)
from src.config.settings import Config


# ── Cache key builders ─────────────────────────────────────────────────────

def _key_list(**kwargs) -> str:
    return f"employees:list:{kwargs}"

def _key_detail(eid: str) -> str:
    return f"employees:detail:{eid}"

def _key_groups(eid: str) -> str:
    return f"employees:{eid}:groups"

def _key_dept_count() -> str:
    return "employees:analytics:dept-count"

def _key_date_range(f, t) -> str:
    return f"employees:date-range:{f}:{t}"


def _invalidate_list_caches():
    delete_cache_by_pattern("employees:list:*")
    delete_cache(_key_dept_count())
    delete_cache_by_pattern("employees:date-range:*")


# ── Service functions ──────────────────────────────────────────────────────

def list_employees(page, limit, sort_by, sort_order, status, department):
    key = _key_list(page=page, limit=limit, sort_by=sort_by,
                    sort_order=sort_order, status=status, department=department)
    cached = get_cache(key)
    if cached:
        return cached

    employees, total = EmployeeRepository.get_list(
        page=page, limit=limit, sort_by=sort_by,
        sort_order=sort_order, status=status, department=department
    )
    result = {
        "employees": employees,
        "pagination": {
            "page": page,
            "limit": limit,
            "total": total,
            "totalPages": -(-total // limit),  # ceiling division
        },
    }
    set_cache(key, result)
    return result


def get_employee_by_id(employee_id: str):
    key = _key_detail(employee_id)
    cached = get_cache(key)
    if cached:
        return cached, None

    employee = EmployeeRepository.get_by_id_with_groups(employee_id)
    if not employee:
        return None, "Employee not found"

    set_cache(key, employee)
    return employee, None


def create_employee(data: dict):
    doc = EmployeeModel.employee_schema(data)
    try:
        result = EmployeeRepository.create(doc)
    except DuplicateKeyError as e:
        field = "employeeCode" if "employeeCode" in str(e) else "email"
        return None, f"Duplicate value for field: {field}"

    _invalidate_list_caches()
    created = EmployeeRepository.get_by_id(str(result.inserted_id))
    return created, None


def update_employee(employee_id: str, data: dict):
    existing = EmployeeRepository.get_by_id(employee_id)
    if not existing:
        return None, "Employee not found"

    update_doc = EmployeeModel.update_schema(data)
    try:
        result = EmployeeRepository.update(employee_id, update_doc)
    except DuplicateKeyError:
        return None, "Duplicate value for email"

    if result and result.matched_count == 0:
        return None, "Employee not found"

    delete_cache(_key_detail(employee_id))
    _invalidate_list_caches()
    updated = EmployeeRepository.get_by_id(employee_id)
    return updated, None


def delete_employee(employee_id: str):
    existing = EmployeeRepository.get_by_id(employee_id)
    if not existing:
        return False, "Employee not found"

    EmployeeRepository.delete(employee_id)
    EmployeeGroupRepository.delete_by_employee(employee_id)

    delete_cache(_key_detail(employee_id))
    delete_cache(_key_groups(employee_id))
    _invalidate_list_caches()
    return True, None


def assign_to_group(employee_id: str, group_id: str):
    employee = EmployeeRepository.get_by_id(employee_id)
    if not employee:
        return None, "Employee not found"

    group = GroupRepository.get_by_id(group_id)
    if not group:
        return None, "Group not found"

    mapping = EmployeeGroupModel.mapping_schema(employee_id, group_id)
    EmployeeGroupRepository.assign(mapping)

    delete_cache(_key_detail(employee_id))
    delete_cache(_key_groups(employee_id))
    return {"employeeId": employee_id, "groupId": group_id}, None


def remove_from_group(employee_id: str, group_id: str):
    employee = EmployeeRepository.get_by_id(employee_id)
    if not employee:
        return False, "Employee not found"

    result = EmployeeGroupRepository.remove(employee_id, group_id)
    if result is None or result.deleted_count == 0:
        return False, "Assignment not found"

    delete_cache(_key_detail(employee_id))
    delete_cache(_key_groups(employee_id))
    return True, None


def get_employee_groups(employee_id: str):
    employee = EmployeeRepository.get_by_id(employee_id)
    if not employee:
        return None, "Employee not found"

    key = _key_groups(employee_id)
    cached = get_cache(key)
    if cached is not None:
        return cached, None

    groups = EmployeeGroupRepository.get_groups_for_employee(employee_id)
    set_cache(key, groups)
    return groups, None


def create_and_assign_group(employee_data: dict, group_id: str):
    """Create employee and assign to group atomically using a MongoDB transaction."""
    # Pre-checks (outside transaction to give clear errors)
    group = GroupRepository.get_by_id(group_id)
    if not group:
        return None, "Group not found"

    doc = EmployeeModel.employee_schema(employee_data)

    session = client.start_session()
    try:
        with session.start_transaction():
            # Insert employee
            emp_result = db.employees.insert_one(doc, session=session)
            emp_id = emp_result.inserted_id

            # Insert employee-group mapping
            mapping = {
                "employeeId": emp_id,
                "groupId": __import__("bson").ObjectId(group_id),
                "assignedAt": datetime.now(timezone.utc),
            }
            db.employee_groups.insert_one(mapping, session=session)

        # Transaction committed — fetch created employee
        _invalidate_list_caches()
        created_emp = EmployeeRepository.get_by_id(str(emp_id))
        return {
            "employee": created_emp,
            "group": {
                "_id": group["_id"],
                "groupCode": group.get("groupCode"),
                "name": group["name"],
                "type": group.get("type"),
            },
        }, None

    except DuplicateKeyError as e:
        field = "employeeCode" if "employeeCode" in str(e) else "email"
        return None, f"Duplicate value for field: {field}"
    except Exception as e:
        return None, str(e)
    finally:
        session.end_session()


def get_department_count():
    key = _key_dept_count()
    cached = get_cache(key)
    if cached is not None:
        return cached

    result = EmployeeRepository.get_department_count()
    set_cache(key, result)
    return result


def get_employees_by_date_range(from_date, to_date):
    key = _key_date_range(from_date.date(), to_date.date())
    cached = get_cache(key)
    if cached is not None:
        return cached

    result = EmployeeRepository.get_by_joining_date_range(from_date, to_date)
    set_cache(key, result)
    return result
