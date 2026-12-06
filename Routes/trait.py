from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from uuid import UUID

from Core.database import get_db
from Core.deps import get_current_user
from Models.user import User
from Schemas.trait import TraitCreate, TraitResponse, TraitUpdate
from Services.trait import TraitService

router = APIRouter(prefix="/traits", tags=["Traits"])

@router.post("/", response_model=TraitResponse, status_code=201)
def create_trait(trait_in: TraitCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    service = TraitService(db)
    return service.create_trait(trait_in, current_user.id)

@router.get("/{trait_id}", response_model=TraitResponse)
def get_trait_by_id(trait_id: UUID, db: Session = Depends(get_db)):
    service = TraitService(db)
    return service.get_trait_by_id(trait_id)

@router.get("/user/{user_id}", response_model=list[TraitResponse])
def get_traits_by_user_id(user_id: UUID, db: Session = Depends(get_db)):
    service = TraitService(db)
    return service.get_traits_by_user_id(user_id)

@router.patch("/{trait_id}", response_model=TraitResponse)
def update_trait(trait_id: UUID, trait_in: TraitUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    service = TraitService(db)
    return service.update_trait(trait_id, trait_in, current_user.id)

@router.delete("/{trait_id}")
def delete_trait(trait_id: UUID, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    service = TraitService(db)
    return service.delete_trait(trait_id, current_user.id)
