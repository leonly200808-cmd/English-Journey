from pwdlib import PasswordHash


class PasswordHashError(Exception):
    """A stored password hash could not be parsed or verified by the configured hasher."""


_password_hash = PasswordHash.recommended()


def hash_password(password: str) -> str:
    if len(password) < 10:
        raise ValueError("Password must be at least 10 characters.")
    return _password_hash.hash(password)


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        return _password_hash.verify(password, stored_hash)
    except Exception as exc:
        raise PasswordHashError("Stored password hash is invalid or unsupported.") from exc
