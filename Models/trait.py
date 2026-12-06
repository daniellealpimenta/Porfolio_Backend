from sqlalchemy.orm import mapped_column, Mapped
from sqlalchemy import ForeignKey
import uuid
from Models.base import BaseORMModel

class Trait(BaseORMModel):
    """Valor ou hobby mostrado na órbita da página Sobre."""
    __tablename__ = "trait"

    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("user.id", ondelete="CASCADE"), nullable=False)
    # 'value' | 'hobby'
    kind: Mapped[str] = mapped_column(nullable=False)
    title: Mapped[str] = mapped_column(nullable=False)
    title_en: Mapped[str] = mapped_column(nullable=True)
    description: Mapped[str] = mapped_column(nullable=True)
    description_en: Mapped[str] = mapped_column(nullable=True)
    # "phosphor:PhNome", como nos projetos
    icon: Mapped[str] = mapped_column(nullable=True)
    position: Mapped[int] = mapped_column(nullable=False, default=0, server_default="0")
