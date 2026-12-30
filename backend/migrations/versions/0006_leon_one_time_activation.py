"""Add one-time local activation codes for the reserved Leon account."""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0006_leon_activation"
down_revision: Union[str, None] = "0005_learning_foundation"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "leon_activations",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("token_hash", sa.String(length=64), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("used_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.PrimaryKeyConstraint("id", name="pk_leon_activations"),
    )
    op.create_index("ix_leon_activations_token_hash", "leon_activations", ["token_hash"], unique=True)


def downgrade() -> None:
    op.drop_index("ix_leon_activations_token_hash", table_name="leon_activations")
    op.drop_table("leon_activations")
