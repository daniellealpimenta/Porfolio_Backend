from sqlalchemy.orm import Session
from Models.moment import Moment
from Schemas.moment import MomentCreate, MomentUpdate
from uuid import UUID

class MomentRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, moment_data: MomentCreate) -> Moment:
        novo_momento = Moment(**moment_data.model_dump())
        self.db.add(novo_momento)
        self.db.commit()
        self.db.refresh(novo_momento)
        return novo_momento

    def get_by_id(self, moment_id: UUID) -> Moment | None:
        return self.db.query(Moment).filter(Moment.id == moment_id).first()

    def get_by_user_id(self, user_id: UUID) -> list[Moment]:
        # Mais recentes primeiro; sem data vão pro fim
        return (
            self.db.query(Moment)
            .filter(Moment.user_id == user_id)
            .order_by(Moment.date.desc().nulls_last(), Moment.created_at.desc())
            .all()
        )

    def update(self, moment_id: UUID, moment_data: MomentUpdate) -> Moment | None:
        momento = self.get_by_id(moment_id)
        if not momento:
            return None

        for field, value in moment_data.model_dump(exclude_unset=True).items():
            setattr(momento, field, value)

        self.db.commit()
        self.db.refresh(momento)
        return momento

    def delete(self, moment_id: UUID) -> bool:
        momento = self.get_by_id(moment_id)
        if not momento:
            return False

        self.db.delete(momento)
        self.db.commit()
        return True
