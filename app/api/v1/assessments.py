from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from datetime import date, timedelta
from typing import Optional
from app.core.database import get_db
from app.core.security import current_user
from app.models import Attempt, Profile, Question, Roadmap, Skill, User
from app.schemas import AssessmentInput
from app.services.roadmaps import build_roadmap

router = APIRouter()


@router.get('/api/v1/assessments/questions')
def questions(skill_id:Optional[str]=None,db:Session=Depends(get_db),u:User=Depends(current_user)):
 q=db.query(Question).filter_by(active=True)
 if skill_id: q=q.filter_by(skill_id=skill_id)
 return [{'id':z.id,'prompt':z.prompt,'options':z.options,'skill_id':z.skill_id,'difficulty':z.difficulty} for z in q.all()]

@router.post('/api/v1/assessments/submit')
def submit(x:AssessmentInput,db:Session=Depends(get_db),u:User=Depends(current_user)):
 ids=[a.question_id for a in x.answers]
 if len(set(ids))!=len(ids): raise HTTPException(422,'Duplicate question IDs')
 qs={q.id:q for q in db.query(Question).filter(Question.id.in_(ids),Question.active.is_(True)).all()}
 if len(qs)!=len(ids): raise HTTPException(404,'Question not found')
 details=[]; correct=0; topics={}
 for a in x.answers:
  q=qs[a.question_id]
  if a.answer_index>=len(q.options): raise HTTPException(422,'Answer index out of range')
  ok=a.answer_index==q.answer_index; correct+=ok; k=q.skill_id or 'general'; topics.setdefault(k,[0,0]); topics[k][0]+=ok; topics[k][1]+=1
  details.append({'question_id':q.id,'selected':a.answer_index,'correct':ok,'correct_index':q.answer_index,'explanation':q.explanation,'skill_id':q.skill_id})
 attempt=Attempt(user_id=u.id,score=round(correct*100/len(ids),2),total=len(ids),details=details); db.add(attempt); db.commit()
 latest=db.query(Roadmap).filter_by(user_id=u.id).order_by(Roadmap.created_at.desc()).first()
 if latest:
  profile=db.query(Profile).filter_by(user_id=u.id).first(); skill_scores={s.name:round(topics[s.id][0]*100/max(1,topics[s.id][1]),2) for s in db.query(Skill).all() if s.id in topics}
  deadline=(profile.deadline if profile and profile.deadline and profile.deadline>date.today() else max([t.due_date for t in latest.tasks if t.due_date and t.due_date>date.today()] or [date.today()+timedelta(days=30)]))
  revised=build_roadmap(db,u,latest.target_role,deadline,profile.daily_minutes if profile else 60,skill_scores); revised.version=latest.version+1; revised.change_reason=f'Updated after assessment {attempt.id}'; db.commit()
 return {'attempt_id':attempt.id,'score':attempt.score,'correct':correct,'total':len(ids),'topic_scores':{k:round(v[0]*100/v[1],2) for k,v in topics.items()},'roadmap_updated':bool(latest),'details':details}

@router.get('/api/v1/assessments/attempts')
def attempts(db:Session=Depends(get_db),u:User=Depends(current_user)): return db.query(Attempt).filter_by(user_id=u.id).order_by(Attempt.submitted_at.desc()).all()
