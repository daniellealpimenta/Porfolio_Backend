"""project icon

Revision ID: d5b2e9f3a8c4
Revises: c4a1d8e2f7b3
Create Date: 2026-11-27 15:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'd5b2e9f3a8c4'
down_revision: Union[str, Sequence[str], None] = 'c4a1d8e2f7b3'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

# Ícone sugerido para cada projeto que já existe (o dono troca no admin)
ICONS = {
    "Croak: Make The Magic": "phosphor:PhMagicWand",
    "Sabour": "phosphor:PhCookingPot",
    "Finora": "phosphor:PhWallet",
    "RoutineSite": "phosphor:PhCalendarCheck",
    "WatchSport": "phosphor:PhWatch",
    "Rolezando": "phosphor:PhCloudSun",
    "ExercisesPackage": "phosphor:PhPackage",
    "Hire Me - Portfólio Pessoal": "phosphor:PhChatCircleText",
    "Swift Data vs Core Data": "phosphor:PhDatabase",
    "ZooWho": "phosphor:PhPawPrint",
    "Pegada": "phosphor:PhFootprints",
    "GamePlay": "phosphor:PhGameController",
}


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column('project', sa.Column('icon', sa.String(), nullable=True))
    project = sa.table('project', sa.column('name', sa.String()), sa.column('icon', sa.String()))
    for name, icon in ICONS.items():
        op.execute(project.update().where(project.c.name == name).values(icon=icon))


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column('project', 'icon')
