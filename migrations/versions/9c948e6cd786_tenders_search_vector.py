"""tenders search vector

Revision ID: 9c948e6cd786
Revises: 9f79be652d43
Create Date: 2026-12-23 10:47:58.627423

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '9c948e6cd786'
down_revision: Union[str, Sequence[str], None] = '9f79be652d43'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        "ALTER TABLE tenders ADD COLUMN search_vector tsvector "
        "GENERATED ALWAYS AS (to_tsvector('french', coalesce(search_text, ''))) STORED"
    )
    op.execute(
        "CREATE INDEX tenders_search_vector_gin ON tenders USING gin (search_vector)"
    )


def downgrade() -> None:
    op.execute("DROP INDEX tenders_search_vector_gin")
    op.execute("ALTER TABLE tenders DROP COLUMN search_vector")