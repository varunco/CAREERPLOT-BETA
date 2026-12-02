from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import require_admin
from app.models import Question, Resource, Skill, User
from app.schemas import QuestionInput, ResourceInput

router = APIRouter()


@router.post('/api/v1/admin/skills',status_code=201)
def add_skill(x:dict,db:Session=Depends(get_db),u:User=Depends(require_admin)):
 s=Skill(name=x['name'],category=x.get('category','core'),base_minutes=x.get('base_minutes',180)); db.add(s); db.commit(); db.refresh(s); return s

@router.post('/api/v1/admin/resources',status_code=201)
def add_resource(x:ResourceInput,db:Session=Depends(get_db),u:User=Depends(require_admin)):
 r=Resource(**x.model_dump()); db.add(r); db.commit(); db.refresh(r); return r

@router.post('/api/v1/admin/questions',status_code=201)
def add_question(x:QuestionInput,db:Session=Depends(get_db),u:User=Depends(require_admin)):
 if x.answer_index>=len(x.options): raise HTTPException(422,'answer_index must select an option')
 q=Question(**x.model_dump()); db.add(q); db.commit(); db.refresh(q); return q

@router.get('/api/v1/admin/content')
def admin_content(db:Session=Depends(get_db),u:User=Depends(require_admin)): return {'skills':db.query(Skill).count(),'resources':db.query(Resource).count(),'questions':db.query(Question).count()}
