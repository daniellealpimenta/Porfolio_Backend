from sqlalchemy.orm import mapped_column, Mapped
from sqlalchemy import ForeignKey, String
from sqlalchemy.dialects.postgresql import ARRAY
from datetime import date as Date
import uuid
from Models.base import BaseORMModel

class Moment(BaseORMModel):
    """Experiência fora do currículo (viagem, evento...) contada com fotos na página Sobre."""
    __tablename__ = "moment"

    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("user.id", ondelete="CASCADE"), nullable=False)
    title: Mapped[str] = mapped_column(nullable=False)
    title_en: Mapped[str] = mapped_column(nullable=True)
    location: Mapped[str] = mapped_column(nullable=True)
    # 'trip' | 'work' | 'event'
    category: Mapped[str] = mapped_column(nullable=True)
    description: Mapped[str] = mapped_column(nullable=True)
    description_en: Mapped[str] = mapped_column(nullable=True)
    date: Mapped[Date] = mapped_column(nullable=True)
    # Caminhos /files/<id>.<ext>; a primeira foto é a capa
    photos: Mapped[list[str]] = mapped_column(ARRAY(String), nullable=False, default=list, server_default="{}")
