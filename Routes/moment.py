from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from uuid import UUID

from Core.database import get_db
from Core.deps import get_current_user
from Models.user import User
from Schemas.moment import MomentCreate, MomentResponse, MomentUpdate
from Services.moment import MomentService

router = APIRouter(prefix="/moments", tags=["Moments"])

@router.post("/", response_model=MomentResponse, status_code=201)
def create_moment(moment_in: MomentCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    service = MomentService(db)
    return service.create_moment(moment_in, current_user.id)

@router.get("/{moment_id}", response_model=MomentResponse)
def get_moment_by_id(moment_id: UUID, db: Session = Depends(get_db)):
    service = MomentService(db)
    return service.get_moment_by_id(moment_id)

@router.get("/user/{user_id}", response_model=list[MomentResponse])
def get_moments_by_user_id(user_id: UUID, db: Session = Depends(get_db)):
    service = MomentService(db)
    return service.get_moments_by_user_id(user_id)

@router.patch("/{moment_id}", response_model=MomentResponse)
def update_moment(moment_id: UUID, moment_in: MomentUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    service = MomentService(db)
    return service.update_moment(moment_id, moment_in, current_user.id)

@router.delete("/{moment_id}")
def delete_moment(moment_id: UUID, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    service = MomentService(db)
    return service.delete_moment(moment_id, current_user.id)
