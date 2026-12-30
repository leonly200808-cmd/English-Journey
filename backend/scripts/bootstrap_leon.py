from __future__ import annotations

import argparse

from sqlalchemy import func, select

from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models import LearnerProfile, User


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Create or repair the local English Journey owner account."
    )
    parser.add_argument("--password", required=True, help="Initial password for Leon.")
    args = parser.parse_args()
    if not args.password:
        parser.error("--password cannot be empty")

    with SessionLocal() as db:
        user = db.scalar(
            select(User).where(func.lower(User.username) == "leon")
        )
        if user is None:
            user = User(
                username="Leon",
                email=None,
                password_hash=hash_password(args.password),
                is_admin=True,
                role="super_admin",
                must_change_password=False,
                is_active=True,
            )
            db.add(user)
            db.flush()
        else:
            user.password_hash = hash_password(args.password)
            user.is_admin = True
            user.role = "super_admin"
            user.must_change_password = False
            user.is_active = True

        profile = db.scalar(
            select(LearnerProfile).where(LearnerProfile.user_id == user.id)
        )
        if profile is None:
            db.add(LearnerProfile(user_id=user.id, display_name="Leon"))

        db.commit()

    print("Leon owner account is ready. Password hash saved to the configured local database.")


if __name__ == "__main__":
    main()
