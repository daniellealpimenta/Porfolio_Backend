from sqlalchemy.orm import Session
from fastapi import HTTPException
from Repositories.trait import TraitRepository
from Schemas.trait import TraitCreate, TraitUpdate
from uuid import UUID

class TraitService:
    def __init__(self, db: Session):
        self.repository = TraitRepository(db)

    def create_trait(self, trait_data: TraitCreate, current_user_id: UUID):
        trait_data.user_id = current_user_id
        return self.repository.create(trait_data)

    def get_trait_by_id(self, trait_id: UUID):
        trait = self.repository.get_by_id(trait_id)
        if not trait:
            raise HTTPException(status_code=404, detail="Item não encontrado")
        return trait

    def get_traits_by_user_id(self, user_id: UUID):
        return self.repository.get_by_user_id(user_id)

    def update_trait(self, trait_id: UUID, trait_data: TraitUpdate, current_user_id: UUID):
        trait = self.get_trait_by_id(trait_id)
        if trait.user_id != current_user_id:
            raise HTTPException(status_code=403, detail="Sem permissão para editar esse item")
        return self.repository.update(trait_id, trait_data)

    def delete_trait(self, trait_id: UUID, current_user_id: UUID):
        trait = self.get_trait_by_id(trait_id)
        if trait.user_id != current_user_id:
            raise HTTPException(status_code=403, detail="Sem permissão para excluir esse item")

        self.repository.delete(trait_id)
        return {"detail": "Item deletado com sucesso"}
