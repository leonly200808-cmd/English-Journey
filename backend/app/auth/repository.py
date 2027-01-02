"""Authentication repository adapter over the existing local user store.

The adapter deliberately preserves user IDs and the current JSON file format. Learning
records continue to use those IDs, so no account or learning-data migration is required.
"""
from .. import storage


def find_user(username: str):
    return storage.find_user(username)


def get_user(user_id: int):
    return storage.get_user(user_id)


def list_users():
    return storage.list_users()


def register_learner(username: str, password_hash: str):
    return storage.register_learner(username, password_hash)


def create_managed_user(username: str, password_hash: str, role: str):
    return storage.create_managed_user(username, password_hash, role)


def create_session(user_id: int):
    return storage.create_session(user_id)


def resolve_session(token: str):
    return storage.resolve_session(token)


def revoke_session(token: str):
    return storage.revoke_token(token)


def revoke_user_sessions(user_id: int):
    return storage.revoke_user_sessions(user_id)


def update_user(user_id: int, **changes):
    return storage.update_user(user_id, **changes)



def update_password_and_revoke_sessions(user_id: int, password_hash: str):
    return storage.update_password_and_revoke_sessions(user_id, password_hash)


def update_user_status(user_id: int, active: bool):
    return storage.update_user_status(user_id, active)


def admin_set_user_gender(user_id: int, gender: str):
    return storage.admin_set_user_gender(user_id, gender)


def delete_user_and_learning_data(user_id: int) -> bool:
    return storage.delete_user_and_learning_data(user_id)
