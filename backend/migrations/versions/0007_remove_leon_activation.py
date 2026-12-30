"""Remove the retired Leon activation-code table."""

from typing import Sequence, Union

from alembic import op

revision: str = "0007_remove_leon_activation"
down_revision: Union[str, None] = "0006_leon_activation"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.drop_index("ix_leon_activations_token_hash", table_name="leon_activations")
    op.drop_table("leon_activations")


def downgrade() -> None:
    # Retired activation codes are intentionally not recreated.
    pass
