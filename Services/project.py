from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException
from Repositories.project import ProjectRepository
from Models.project import Project
from Models.project_like import ProjectLike

from Schemas.project import ProjectCreate, ProjectResponse, ProjectBase, Category, ProjectUpdate
from uuid import UUID

# Quantas curtidas uma mesma rede (IP) pode dar num projeto. Mais de uma porque
# escritório, faculdade e Academy dividem o mesmo IP entre várias pessoas.
MAX_LIKES_PER_IP = 3

class ProjectService:
    def __init__(self, db: Session):
        self.repository = ProjectRepository(db)

    def create_project(self, project_data: ProjectCreate, current_user_id: UUID):
        project_data.user_id = current_user_id
        if project_data.pinned:
            self._unpin_others(current_user_id)
        return self.repository.create(project_data)

    def _unpin_others(self, user_id: UUID, keep_id: UUID | None = None):
        # Só um projeto fixado por usuário: fixar um novo solta o anterior
        query = self.repository.db.query(Project).filter(Project.user_id == user_id, Project.pinned.is_(True))
        if keep_id:
            query = query.filter(Project.id != keep_id)
        query.update({Project.pinned: False}, synchronize_session=False)

    def get_project(self, project_id: UUID):
        project = self.repository.get_by_id(project_id)
        if not project:
            raise HTTPException(status_code=404, detail="Projeto não encontrado")
        return project

    def get_all_projects(self):
        return self.repository.get_all()

    def get_projects_by_user(self, user_id: UUID):
        return self.repository.get_by_user_id(user_id)

    def get_projects_by_category(self, category: str):
        try:
            cat_enum = Category(category)
        except ValueError:
            raise HTTPException(status_code=400, detail=f"Categoria inválida: {category}")
        return self.repository.get_by_category(cat_enum)

    def update_project(self, project_id: UUID, project_data: ProjectUpdate, current_user_id: UUID):
        project = self.get_project(project_id)
        if project.user_id != current_user_id:
            raise HTTPException(status_code=403, detail="Sem permissão para editar esse projeto")

        if project_data.pinned:
            self._unpin_others(current_user_id, keep_id=project_id)
        updated = self.repository.update(project_id, project_data)
        return updated

    def delete_project(self, project_id: UUID, current_user_id: UUID):
        project = self.get_project(project_id)
        if project.user_id != current_user_id:
            raise HTTPException(status_code=403, detail="Sem permissão para excluir esse projeto")

        self.repository.delete(project_id)
        return {"detail": "Projeto deletado com sucesso"}

    def _get_like(self, project_id: UUID, visitor_id: str) -> ProjectLike | None:
        return self.repository.db.query(ProjectLike).filter(
            ProjectLike.project_id == project_id,
            ProjectLike.visitor_id == visitor_id
        ).first()

    def like_project(self, project_id: UUID, visitor_id: str, ip_hash: str):
        project = self.get_project(project_id)

        if self._get_like(project_id, visitor_id):
            return project  # esse visitante já curtiu — idempotente, não soma de novo

        # Aba anônima ou cookie apagado geram um visitante novo; o IP segura isso
        likes_from_ip = self.repository.db.query(ProjectLike).filter(
            ProjectLike.project_id == project_id,
            ProjectLike.ip_hash == ip_hash
        ).count()
        if likes_from_ip >= MAX_LIKES_PER_IP:
            raise HTTPException(status_code=429, detail="Esta rede já curtiu esse projeto.")

        self.repository.db.add(ProjectLike(project_id=project_id, visitor_id=visitor_id, ip_hash=ip_hash))
        project.likes = (project.likes or 0) + 1
        try:
            self.repository.db.commit()
        except IntegrityError:
            # Dois cliques simultâneos do mesmo visitante: a constraint única barrou o segundo
            self.repository.db.rollback()
        self.repository.db.refresh(project)
        return project

    def unlike_project(self, project_id: UUID, visitor_id: str):
        project = self.get_project(project_id)

        like = self._get_like(project_id, visitor_id)
        if not like:
            return project  # esse visitante não tinha curtido — nada a desfazer

        self.repository.db.delete(like)
        project.likes = max(0, (project.likes or 0) - 1)
        self.repository.db.commit()
        self.repository.db.refresh(project)
        return project

    def get_liked_project_ids(self, visitor_id: str) -> list[UUID]:
        rows = self.repository.db.query(ProjectLike.project_id).filter(
            ProjectLike.visitor_id == visitor_id
        ).all()
        return [r[0] for r in rows]
