from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import current_user
from app.models import Profile, User
from app.schemas import ProfileInput

router = APIRouter()


@router.get('/api/v1/profile')
def get_profile(db:Session=Depends(get_db),u:User=Depends(current_user)):
 p=db.query(Profile).filter_by(user_id=u.id).first()
 return {k:getattr(p,k) for k in ('id','user_id','full_name','college','graduation_year','target_role','target_company','deadline','daily_minutes')}

@router.put('/api/v1/profile')
def update_profile(x:ProfileInput,db:Session=Depends(get_db),u:User=Depends(current_user)):
 p=db.query(Profile).filter_by(user_id=u.id).first()
 for k,v in x.model_dump().items(): setattr(p,k,v)
 db.commit(); db.refresh(p); return {k:getattr(p,k) for k in ('id','user_id','full_name','college','graduation_year','target_role','target_company','deadline','daily_minutes')}
