"""make sprint project optional

Revision ID: cbd5f716757e
Revises: 03a1dcf218a1
Create Date: 2026-05-12 10:20:14.394028

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'cbd5f716757e'
down_revision: Union[str, Sequence[str], None] = '03a1dcf218a1'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.alter_column(
        "sprints",
        "project_id",
        existing_type=sa.Integer(),
        nullable=True,
    )

    op.alter_column(
        "sprints",
        "board_id",
        existing_type=sa.Integer(),
        nullable=True,
    )


def downgrade() -> None:
    op.alter_column(
        "sprints",
        "project_id",
        existing_type=sa.Integer(),
        nullable=False,
    )

    op.alter_column(
        "sprints",
        "board_id",
        existing_type=sa.Integer(),
        nullable=False,
    )
