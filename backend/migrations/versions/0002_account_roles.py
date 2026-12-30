"""Introduce explicit three-tier account roles."""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0002_account_roles"
down_revision: Union[str, None] = "0001_initial_accounts"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "users",
        sa.Column("role", sa.String(length=20), nullable=False, server_default="learner"),
    )
    op.execute(
        "UPDATE users SET role = CASE "
        "WHEN lower(username) = 'leon' THEN 'super_admin' "
        "WHEN is_admin = 1 THEN 'admin' "
        "ELSE 'learner' END"
    )
    with op.batch_alter_table("users") as batch_op:
        batch_op.create_check_constraint(
            "valid_role", "role IN ('super_admin', 'admin', 'learner')"
        )


def downgrade() -> None:
    with op.batch_alter_table("users") as batch_op:
        batch_op.drop_constraint("ck_users_valid_role", type_="check")
        batch_op.drop_column("role")
