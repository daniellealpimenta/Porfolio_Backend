"""english content fields

Revision ID: b7e2c1a94d3f
Revises: 9593509559fe
Create Date: 2026-10-29 18:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'b7e2c1a94d3f'
down_revision: Union[str, Sequence[str], None] = '9593509559fe'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

# Colunas em inglês, todas opcionais: vazio = o site mostra o texto em PT
COLUMNS = {
    'user': ['description_en', 'main_phrase_en'],
    'project': ['name_en', 'description_en'],
    'skill': ['name_en', 'description_en'],
    'experience': ['position_en', 'description_en'],
    'certificate': ['description_en'],
    'recommendation': ['description_en'],
    'project_image': ['description_en'],
}


def upgrade() -> None:
    """Upgrade schema."""
    for table, columns in COLUMNS.items():
        for column in columns:
            op.add_column(table, sa.Column(column, sa.String(), nullable=True))


def downgrade() -> None:
    """Downgrade schema."""
    for table, columns in COLUMNS.items():
        for column in columns:
            op.drop_column(table, column)
