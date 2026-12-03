"""enable pgvector

Revision ID: 3c488e696ca5
Revises: 
Create Date: 2026-12-03 11:22:06.358862

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '3c488e696ca5'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")



def downgrade() -> None:
    """Downgrade schema."""
    op.execute("DROP EXTENSION IF  EXISTS vector")

