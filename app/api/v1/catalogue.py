from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from typing import Optional
from app.core.database import get_db
from app.core.security import current_user
from app.models import Resource, Skill, User

router = APIRouter()


@router.get('/api/v1/catalogue/skills')
def skills(db:Session=Depends(get_db),u:User=Depends(current_user)): return db.query(Skill).filter_by(active=True).all()

@router.get('/api/v1/resources')
def resources(skill_id:Optional[str]=None,db:Session=Depends(get_db),u:User=Depends(current_user)):
 q=db.query(Resource).filter_by(active=True,verified=True)
 if skill_id: q=q.filter_by(skill_id=skill_id)
 return q.all()
