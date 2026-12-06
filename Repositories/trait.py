from sqlalchemy.orm import Session
from Models.trait import Trait
from Schemas.trait import TraitCreate, TraitUpdate
from uuid import UUID

class TraitRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, trait_data: TraitCreate) -> Trait:
        novo_traco = Trait(**trait_data.model_dump())
        self.db.add(novo_traco)
        self.db.commit()
        self.db.refresh(novo_traco)
        return novo_traco

    def get_by_id(self, trait_id: UUID) -> Trait | None:
        return self.db.query(Trait).filter(Trait.id == trait_id).first()

    def get_by_user_id(self, user_id: UUID) -> list[Trait]:
        return (
            self.db.query(Trait)
            .filter(Trait.user_id == user_id)
            .order_by(Trait.position, Trait.created_at)
            .all()
        )

    def update(self, trait_id: UUID, trait_data: TraitUpdate) -> Trait | None:
        traco = self.get_by_id(trait_id)
        if not traco:
            return None

        for field, value in trait_data.model_dump(exclude_unset=True).items():
            setattr(traco, field, value)

        self.db.commit()
        self.db.refresh(traco)
        return traco

    def delete(self, trait_id: UUID) -> bool:
        traco = self.get_by_id(trait_id)
        if not traco:
            return False

        self.db.delete(traco)
        self.db.commit()
        return True
