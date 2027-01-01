"""Compatibility adapter for older callers; new auth code uses app.auth.passwords."""
from .auth.passwords import PasswordHashError, hash_password, verify_password as _verify_password


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        return _verify_password(password, stored_hash)
    except PasswordHashError:
        return False
