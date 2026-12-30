"""Add independent character-experience preference to learner profiles."""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0003_profile_preferences"
down_revision: Union[str, None] = "0002_account_roles"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "learner_profiles",
        sa.Column("experience_character", sa.String(length=10), nullable=True),
    )
    with op.batch_alter_table("learner_profiles") as batch_op:
        batch_op.create_check_constraint(
            "valid_experience_character",
            "experience_character IS NULL OR experience_character IN ('male', 'female')",
        )


def downgrade() -> None:
    with op.batch_alter_table("learner_profiles") as batch_op:
        batch_op.drop_constraint("ck_learner_profiles_valid_experience_character", type_="check")
        batch_op.drop_column("experience_character")
