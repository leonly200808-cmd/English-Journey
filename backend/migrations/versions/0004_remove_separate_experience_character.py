"""Remove the superseded independent story-character preference."""

from typing import Sequence, Union

from alembic import op

revision: str = "0004_remove_separate_experience_character"
down_revision: Union[str, None] = "0003_profile_preferences"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    with op.batch_alter_table("learner_profiles") as batch_op:
        batch_op.drop_constraint(
            op.f("ck_learner_profiles_valid_experience_character"),
            type_="check",
        )
        batch_op.drop_column("experience_character")


def downgrade() -> None:
    import sqlalchemy as sa

    with op.batch_alter_table("learner_profiles") as batch_op:
        batch_op.add_column(sa.Column("experience_character", sa.String(length=10), nullable=True))
        batch_op.create_check_constraint(
            "valid_experience_character",
            "experience_character IS NULL OR experience_character IN ('male', 'female')",
        )
