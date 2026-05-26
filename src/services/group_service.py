from pymongo.errors import DuplicateKeyError

from src.models.group_model import GroupModel
from src.repositories.group_repository import GroupRepository
from src.repositories.employee_group_repository import EmployeeGroupRepository
from src.utils.cache_helper import get_cache, set_cache, delete_cache

_KEY_LIST = "groups:list"


def _key_detail(gid: str) -> str:
    return f"groups:detail:{gid}"


def list_groups():
    cached = get_cache(_KEY_LIST)
    if cached is not None:
        return cached
    groups = GroupRepository.get_all()
    set_cache(_KEY_LIST, groups)
    return groups


def get_group_by_id(group_id: str):
    key = _key_detail(group_id)
    cached = get_cache(key)
    if cached:
        return cached, None
    group = GroupRepository.get_by_id(group_id)
    if not group:
        return None, "Group not found"
    set_cache(key, group)
    return group, None


def create_group(data: dict):
    doc = GroupModel.group_schema(data)
    try:
        result = GroupRepository.create(doc)
    except DuplicateKeyError:
        return None, "groupCode already exists"
    delete_cache(_KEY_LIST)
    return GroupRepository.get_by_id(str(result.inserted_id)), None


def update_group(group_id: str, data: dict):
    group = GroupRepository.get_by_id(group_id)
    if not group:
        return None, "Group not found"
    update_doc = GroupModel.update_schema(data)
    GroupRepository.update(group_id, update_doc)
    delete_cache(_key_detail(group_id))
    delete_cache(_KEY_LIST)
    return GroupRepository.get_by_id(group_id), None


def delete_group(group_id: str):
    group = GroupRepository.get_by_id(group_id)
    if not group:
        return False, "Group not found"
    GroupRepository.delete(group_id)
    EmployeeGroupRepository.delete_by_group(group_id)
    delete_cache(_key_detail(group_id))
    delete_cache(_KEY_LIST)
    return True, None


def get_group_members(group_id: str):
    group = GroupRepository.get_by_id(group_id)
    if not group:
        return None, "Group not found"
    members = GroupRepository.get_members(group_id)
    return members, None
