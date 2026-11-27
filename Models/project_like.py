from sqlalchemy.orm import mapped_column, Mapped
from sqlalchemy import ForeignKey, Index, UniqueConstraint
import uuid
from Models.base import BaseORMModel


class ProjectLike(BaseORMModel):
    __tablename__ = "project_like"
    __table_args__ = (
        UniqueConstraint("project_id", "visitor_id", name="uq_project_like_project_visitor"),
        Index("ix_project_like_project_ip", "project_id", "ip_hash"),
    )

    project_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("project.id", ondelete="CASCADE"), nullable=False)
    # Identificador anônimo emitido e assinado pela API e guardado num cookie no
    # navegador do visitante — não há login de visitante público, então é o jeito
    # de saber "quem" já curtiu.
    visitor_id: Mapped[str] = mapped_column(nullable=False)
    # Hash do IP (nunca o IP em si). Limita quantas curtidas uma mesma rede dá num
    # projeto, pra aba anônima ou cookie apagado não virarem curtidas infinitas.
    # Vazio nas curtidas antigas, de antes desse limite existir.
    ip_hash: Mapped[str] = mapped_column(nullable=True)
