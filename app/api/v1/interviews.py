from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import current_user
from app.models import Interview, User
from app.schemas import InterviewInput, InterviewReply

router = APIRouter()


@router.post('/api/v1/interviews',status_code=201)
def start_interview(x:InterviewInput,db:Session=Depends(get_db),u:User=Depends(current_user)):
 s=Interview(user_id=u.id,target_role=x.target_role,transcript=[{'speaker':'assistant','text':f'Tell me about a project that shows your skills for a {x.target_role} role.'}]); db.add(s); db.commit(); db.refresh(s); return s

@router.post('/api/v1/interviews/{sid}/answers')
def answer_interview(sid:str,x:InterviewReply,db:Session=Depends(get_db),u:User=Depends(current_user)):
 s=db.query(Interview).filter_by(id=sid,user_id=u.id).first()
 if not s: raise HTTPException(404,'Interview not found')
 if s.status!='active': raise HTTPException(409,'Interview is closed')
 tr=list(s.transcript or []); tr.extend([{'speaker':'student','text':x.answer},{'speaker':'assistant','text':'What was the technical challenge and how did you measure the result?'}]); s.transcript=tr; db.commit(); return s

@router.post('/api/v1/interviews/{sid}/complete')
def complete_interview(sid:str,db:Session=Depends(get_db),u:User=Depends(current_user)):
 s=db.query(Interview).filter_by(id=sid,user_id=u.id).first()
 if not s: raise HTTPException(404,'Interview not found')
 s.status='completed'; s.feedback={'answer_count':sum(m['speaker']=='student' for m in s.transcript),'coaching':'Explain context, your actions, technical choices and measurable results. This is a checklist, not an AI evaluation.'}; db.commit(); return s

@router.post('/api/v1/interviews/{sid}/ai-answer')
async def ai_interview_answer(sid:str,x:InterviewReply,db:Session=Depends(get_db),u:User=Depends(current_user)):
 s=db.query(Interview).filter_by(id=sid,user_id=u.id).first()
 if not s: raise HTTPException(404,'Interview not found')
 if s.status!='active': raise HTTPException(409,'Interview is closed')
 history=list(s.transcript or [])[-12:]
 data=await __import__('app.ai',fromlist=['json_completion']).json_completion('Act as a supportive technical interviewer. Evaluate the candidate answer for correctness, clarity, completeness, and concrete examples. Scores must be integers 1-5. Give one short improvement and one role-relevant follow-up question. Do not claim objective hiring readiness. Return keys: scores (object with correctness, clarity, completeness, examples), improvement (string), next_question (string).',{'target_role':s.target_role,'recent_transcript':history,'candidate_answer':x.answer},500)
 if data:
  try:
   scores={k:max(1,min(5,int(data['scores'][k]))) for k in ('correctness','clarity','completeness','examples')}; improvement=str(data['improvement'])[:500]; next_q=str(data['next_question'])[:700]
  except Exception: data=None
 if not data:
  scores={'correctness':3,'clarity':3,'completeness':3,'examples':2}; improvement='Add a concrete example, explain your own contribution, and include the result.'; next_q='What trade-off did you consider, and what would you change if you repeated the project?'
 tr=list(s.transcript or []); tr.extend([{'speaker':'student','text':x.answer,'evaluation':{'scores':scores,'improvement':improvement}},{'speaker':'assistant','text':next_q}]); s.transcript=tr; db.commit(); return {'session_id':s.id,'scores':scores,'improvement':improvement,'next_question':next_q,'source':'openrouter' if data else 'deterministic','session':s}
