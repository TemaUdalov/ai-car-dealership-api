"""enable pgvector extension

Revision ID: 1066d0fe7365
Revises: 8ad1d977860e
Create Date: 2026-12-22 12:50:53.583068

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '1066d0fe7365'
down_revision: Union[str, Sequence[str], None] = '8ad1d977860e'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")
    pass


def downgrade() -> None:
    op.execute("DROP EXTENSION IF EXISTS vector")
    pass
