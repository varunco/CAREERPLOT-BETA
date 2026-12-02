from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from typing import Optional
from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import current_user
from app.models import Roadmap, Resource, Skill, StudyGuidance, StudySession, Task, User
from app.schemas import GuideOut, StudySessionInput

router = APIRouter()


@router.post('/api/v1/study-sessions',status_code=201)
def log_study(x:StudySessionInput,db:Session=Depends(get_db),u:User=Depends(current_user)):
 task=None
 if x.task_id:
  task=db.query(Task).join(Roadmap).filter(Task.id==x.task_id,Roadmap.user_id==u.id).first()
  if not task: raise HTTPException(404,'Roadmap task not found')
  if task.status=='pending': task.status='in_progress'
 row=StudySession(user_id=u.id,task_id=x.task_id,planned_minutes=x.planned_minutes,actual_minutes=x.actual_minutes,reflection=x.reflection); db.add(row); db.commit(); db.refresh(row); return row

@router.get('/api/v1/study-sessions')
def study_history(limit:int=50,db:Session=Depends(get_db),u:User=Depends(current_user)):
 limit=max(1,min(limit,100)); return db.query(StudySession).filter_by(user_id=u.id).order_by(StudySession.created_at.desc()).limit(limit).all()

@router.get('/api/v1/roadmaps/{rid}/study-guide')
async def study_guide(rid:str,db:Session=Depends(get_db),u:User=Depends(current_user)):
 plan=db.query(Roadmap).filter_by(id=rid,user_id=u.id).first()
 if not plan: raise HTTPException(404,'Roadmap not found')
 pending=[{'id':t.id,'title':t.title,'minutes':t.estimated_minutes,'priority':t.priority,'status':t.status,'resource_url':t.resource_url} for t in plan.tasks if t.status!='completed']
 candidates=[{'id':r.id,'title':r.title,'url':r.url,'kind':r.kind} for r in db.query(Resource).filter_by(active=True,verified=True).all()]
 data=await __import__('app.ai',fromlist=['json_completion']).json_completion('You are a study coach. Use only provided tasks and resource IDs. Do not change deadlines, scores, or facts. Return focus (short list), practice_steps (short list), timebox_minutes (integer), reason (one short sentence), resource_ids (only IDs from provided catalogue).',{'role':plan.target_role,'pending_tasks':pending[:12],'verified_catalogue':candidates[:30]},500)
 valid_ids={r['id'] for r in candidates};
 if data:
  try:
   guide=GuideOut.model_validate({'focus':data.get('focus',[]),'practice_steps':data.get('practice_steps',[]),'timebox_minutes':data.get('timebox_minutes',45),'reason':data.get('reason','Based on pending roadmap tasks.'),'resource_ids':[x for x in data.get('resource_ids',[]) if x in valid_ids],'source':'openrouter'})
  except Exception: data=None
 if not data:
  first=pending[0] if pending else None; chosen=[r for r in candidates if first and r['url']==first['resource_url']]
  guide=GuideOut(focus=[first['title']] if first else ['Review recent assessment results'],practice_steps=['Study the linked verified resource','Write a short summary from memory','Complete practice questions for this topic'],timebox_minutes=min(60,first['minutes']) if first else 30,reason='Generated from your next incomplete roadmap task; no AI provider response was available.',resource_ids=[r['id'] for r in chosen],source='deterministic')
 snapshot=StudyGuidance(user_id=u.id,roadmap_id=plan.id,payload=guide.model_dump()); db.add(snapshot); db.commit(); return {**guide.model_dump(),'guidance_id':snapshot.id,'created_at':snapshot.created_at}

@router.get('/api/v1/resources/recommendations')
async def recommend_resources(roadmap_id:Optional[str]=None,db:Session=Depends(get_db),u:User=Depends(current_user)):
 q=db.query(Roadmap).filter_by(user_id=u.id)
 if roadmap_id: q=q.filter_by(id=roadmap_id)
 plan=q.order_by(Roadmap.created_at.desc()).first()
 if roadmap_id and not plan: raise HTTPException(404,'Roadmap not found')
 tasks=sorted([t for t in (plan.tasks if plan else []) if t.status!='completed'],key=lambda t:t.priority,reverse=True)
 candidates=[]
 for task in tasks[:12]:
  skill=db.get(Skill,task.skill_id) if task.skill_id else None
  for r in db.query(Resource).filter_by(skill_id=task.skill_id,active=True,verified=True).all(): candidates.append({'id':r.id,'title':r.title,'url':r.url,'kind':r.kind,'skill':skill.name if skill else task.title,'task_id':task.id,'priority':task.priority})
 candidates=candidates[:30]; chosen_ids=[r['id'] for r in candidates]; explanations={}
 if candidates:
  data=await __import__('app.ai',fromlist=['json_completion']).json_completion('Choose useful resources for the next incomplete tasks. Return picks as objects with resource_id and reason. Use only provided IDs. Do not invent URLs.',{'target_role':plan.target_role if plan else None,'resources':candidates},400)
  if data:
   for item in data.get('picks',[]):
    if isinstance(item,dict) and item.get('resource_id') in chosen_ids and isinstance(item.get('reason'),str): explanations[item['resource_id']]=item['reason'][:240]
 return {'roadmap_id':plan.id if plan else None,'items':[{'id':c['id'],'title':c['title'],'url':c['url'],'kind':c['kind'],'skill':c['skill'],'task_id':c['task_id'],'priority':c['priority'],'reason':explanations.get(c['id'],'Verified catalogue resource linked to an incomplete priority task.')} for c in candidates]}

@router.get('/api/v1/ai/status')
def ai_status(u:User=Depends(current_user)):
 from app.ai import config
 return {'enabled':bool(config.openrouter_api_key),'provider':'openrouter' if config.openrouter_api_key else None,'model':config.openrouter_model if config.openrouter_api_key else None}
