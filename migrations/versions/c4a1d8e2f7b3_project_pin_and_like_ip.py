"""project pin and like ip

Revision ID: c4a1d8e2f7b3
Revises: b7e2c1a94d3f
Create Date: 2026-11-27 12:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'c4a1d8e2f7b3'
down_revision: Union[str, Sequence[str], None] = 'b7e2c1a94d3f'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column('project', sa.Column('pinned', sa.Boolean(), server_default='false', nullable=False))
    op.add_column('project_like', sa.Column('ip_hash', sa.String(), nullable=True))
    op.create_index('ix_project_like_project_ip', 'project_like', ['project_id', 'ip_hash'], unique=False)


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index('ix_project_like_project_ip', table_name='project_like')
    op.drop_column('project_like', 'ip_hash')
    op.drop_column('project', 'pinned')
