# API request entry layer or Request control layer. The most important backend file, because every client request enters
# backend through routes

from flask import Blueprint, request      # Blueprint - Modular API grouping system, request - Incoming HTTP request object
from src.api.v1.employees.validator import EmployeeValidator
from src.services import employee_service
from src.utils.response import success_response, error_response

employee_bp = Blueprint(
    "employees",
    __name__,
    url_prefix="/api/v1/employees"
)

# Special/Analytics routes — Must be before "/<employee_id>"

# Query 3: Department-wise employee count using $group aggregation.
@employee_bp.route("/analytics/department-count", methods=["GET"])
def department_count():
    data = employee_service.get_department_count()
    return success_response(data, "Department count fetched successfully")

# Query 4: Employees joined within a date range.
@employee_bp.route("/joining-date-range", methods=["GET"])
def joining_date_range():
    ok, err, params = EmployeeValidator.validate_date_range(request.args)
    if not ok:
        return error_response(err, 400)

    employees = employee_service.get_employees_by_date_range(
        params["from_date"], params["to_date"]
    )
    return success_response(employees, "Employees fetched by joining date range")

@employee_bp.route("/create-and-assign-group", methods=["POST"])
def create_and_assign():
    """
    Multi-step workflow: create employee + assign to group in a MongoDB transaction.
    If either step fails, both are rolled back.
    """
    data = request.get_json(silent=True)
    if not data:
        return error_response("Request body must be JSON", 400)

    ok, err = EmployeeValidator.validate_create_and_assign(data)
    if not ok:
        return error_response(err, 400)

    result, err = employee_service.create_and_assign_group(
        data["employee"], data["groupId"]
    )
    if err:
        return error_response(err, 400)

    return success_response(
        result, "Employee created and assigned to group successfully", 201
    )

# Core CRUD
@employee_bp.route("/", methods=["GET"])
def list_employees():
    """
    Query 1: Paginated, filtered, sorted employee list.
    Supported params: page, limit, sortBy, sortOrder, status, department
    """
    ok, err, params = EmployeeValidator.validate_list_query(request.args)
    if not ok:
        return error_response(err, 400)

    result = employee_service.list_employees(**params)
    return success_response(result, "Employees fetched successfully")

@employee_bp.route("/", methods=["POST"])
def create_employee():
    data = request.get_json(silent=True)
    if not data:
        return error_response("Request body must be JSON", 400)

    ok, err = EmployeeValidator.validate_create(data)
    if not ok:
        return error_response(err, 400)

    employee, err = employee_service.create_employee(data)
    if err:
        return error_response(err, 409)

    return success_response(employee, "Employee created successfully", 201)

@employee_bp.route("/<employee_id>", methods=["GET"])
def get_employee(employee_id):
    """Query 2: Single employee with group details via $lookup aggregation."""
    employee, err = employee_service.get_employee_by_id(employee_id)
    if err:
        return error_response(err, 404)
    return success_response(employee, "Employee fetched successfully")

@employee_bp.route("/<employee_id>", methods=["PUT"])
def update_employee(employee_id):
    data = request.get_json(silent=True)
    if not data:
        return error_response("Request body must be JSON", 400)

    ok, err = EmployeeValidator.validate_update(data)
    if not ok:
        return error_response(err, 400)

    employee, err = employee_service.update_employee(employee_id, data)
    if err:
        return error_response(err, 404)

    return success_response(employee, "Employee updated successfully")


@employee_bp.route("/<employee_id>", methods=["DELETE"])
def delete_employee(employee_id):
    ok, err = employee_service.delete_employee(employee_id)
    if not ok:
        return error_response(err, 404)
    return success_response(None, "Employee deleted successfully")

# Group Assignment 

@employee_bp.route("/<employee_id>/groups", methods=["GET"])
def get_employee_groups(employee_id):
    groups, err = employee_service.get_employee_groups(employee_id)
    if err:
        return error_response(err, 404)
    return success_response(groups, "Employee groups fetched successfully")


@employee_bp.route("/<employee_id>/groups/<group_id>", methods=["POST"])
def assign_group(employee_id, group_id):
    result, err = employee_service.assign_to_group(employee_id, group_id)
    if err:
        status = 404 if "not found" in err.lower() else 400
        return error_response(err, status)
    return success_response(result, "Employee assigned to group successfully", 201)


@employee_bp.route("/<employee_id>/groups/<group_id>", methods=["DELETE"])
def remove_group(employee_id, group_id):
    ok, err = employee_service.remove_from_group(employee_id, group_id)
    if not ok:
        return error_response(err, 404)
    return success_response(None, "Employee removed from group successfully")

# Complete flow of this file
# Client/API Request -> routes.py -> validator.py -> service.py -> repository.py -> MongoDB -> Response returned