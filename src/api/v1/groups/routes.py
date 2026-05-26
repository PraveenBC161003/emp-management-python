from flask import Blueprint, request

from src.api.v1.groups.validator import GroupValidator
from src.services import group_service
from src.utils.response import success_response, error_response

group_bp = Blueprint(
    "groups",
    __name__,
    url_prefix="/api/v1/groups"
)


@group_bp.route("/", methods=["GET"])
def list_groups():
    groups = group_service.list_groups()
    return success_response(groups, "Groups fetched successfully")


@group_bp.route("/", methods=["POST"])
def create_group():
    data = request.get_json(silent=True)
    if not data:
        return error_response("Request body must be JSON", 400)

    ok, err = GroupValidator.validate_create(data)
    if not ok:
        return error_response(err, 400)

    group, err = group_service.create_group(data)
    if err:
        return error_response(err, 409)

    return success_response(group, "Group created successfully", 201)


@group_bp.route("/<group_id>", methods=["GET"])
def get_group(group_id):
    group, err = group_service.get_group_by_id(group_id)
    if err:
        return error_response(err, 404)
    return success_response(group, "Group fetched successfully")


@group_bp.route("/<group_id>", methods=["PUT"])
def update_group(group_id):
    data = request.get_json(silent=True)
    if not data:
        return error_response("Request body must be JSON", 400)

    ok, err = GroupValidator.validate_update(data)
    if not ok:
        return error_response(err, 400)

    group, err = group_service.update_group(group_id, data)
    if err:
        return error_response(err, 404)

    return success_response(group, "Group updated successfully")


@group_bp.route("/<group_id>", methods=["DELETE"])
def delete_group(group_id):
    ok, err = group_service.delete_group(group_id)
    if not ok:
        return error_response(err, 404)
    return success_response(None, "Group deleted successfully")


@group_bp.route("/<group_id>/members", methods=["GET"])
def get_members(group_id):
    """Return all employees in a group with their details."""
    members, err = group_service.get_group_members(group_id)
    if err:
        return error_response(err, 404)
    return success_response(members, "Group members fetched successfully")
