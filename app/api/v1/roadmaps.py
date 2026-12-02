from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from datetime import date
from app.core.database import get_db
from app.core.security import current_user
from app.models import Roadmap, Task, User
from app.schemas import PlanInput, TaskInput
from app.services.roadmaps import build_roadmap

router = APIRouter()


@router.post('/api/v1/roadmaps',status_code=201)
def create_roadmap(x:PlanInput,db:Session=Depends(get_db),u:User=Depends(current_user)):
 if x.deadline<=date.today(): raise HTTPException(422,'Deadline must be in the future')
 return build_roadmap(db,u,x.target_role,x.deadline,x.daily_minutes,x.scores)

@router.get('/api/v1/roadmaps')
def roadmaps(db:Session=Depends(get_db),u:User=Depends(current_user)): return db.query(Roadmap).filter_by(user_id=u.id).order_by(Roadmap.created_at.desc()).all()

@router.get('/api/v1/roadmaps/{rid}')
def roadmap(rid:str,db:Session=Depends(get_db),u:User=Depends(current_user)):
 r=db.query(Roadmap).filter_by(id=rid,user_id=u.id).first()
 if not r: raise HTTPException(404,'Roadmap not found')
 return r

@router.patch('/api/v1/roadmaps/tasks/{tid}')
def task_update(tid:str,x:TaskInput,db:Session=Depends(get_db),u:User=Depends(current_user)):
 t=db.query(Task).join(Roadmap).filter(Task.id==tid,Roadmap.user_id==u.id).first()
 if not t: raise HTTPException(404,'Task not found')
 t.status=x.status; db.commit(); return t
