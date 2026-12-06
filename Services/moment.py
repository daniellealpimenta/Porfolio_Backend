from sqlalchemy.orm import Session
from fastapi import HTTPException
from Repositories.moment import MomentRepository
from Schemas.moment import MomentCreate, MomentUpdate
from Services.storage_service import FILE_PATH_RE
from uuid import UUID

class MomentService:
    def __init__(self, db: Session):
        self.repository = MomentRepository(db)

    @staticmethod
    def _check_photos(photos: list[str] | None):
        # Só fotos enviadas pelo upload: link externo (ex: LinkedIn, Instagram) expira
        if photos and not all(FILE_PATH_RE.match(p) for p in photos):
            raise HTTPException(status_code=400, detail="Envie as fotos pelo upload do admin.")

    def create_moment(self, moment_data: MomentCreate, current_user_id: UUID):
        moment_data.user_id = current_user_id
        self._check_photos(moment_data.photos)
        return self.repository.create(moment_data)

    def get_moment_by_id(self, moment_id: UUID):
        moment = self.repository.get_by_id(moment_id)
        if not moment:
            raise HTTPException(status_code=404, detail="Momento não encontrado")
        return moment

    def get_moments_by_user_id(self, user_id: UUID):
        return self.repository.get_by_user_id(user_id)

    def update_moment(self, moment_id: UUID, moment_data: MomentUpdate, current_user_id: UUID):
        moment = self.get_moment_by_id(moment_id)
        if moment.user_id != current_user_id:
            raise HTTPException(status_code=403, detail="Sem permissão para editar esse momento")
        self._check_photos(moment_data.photos)
        return self.repository.update(moment_id, moment_data)

    def delete_moment(self, moment_id: UUID, current_user_id: UUID):
        moment = self.get_moment_by_id(moment_id)
        if moment.user_id != current_user_id:
            raise HTTPException(status_code=403, detail="Sem permissão para excluir esse momento")

        self.repository.delete(moment_id)
        return {"detail": "Momento deletado com sucesso"}
