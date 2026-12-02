from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import current_user
from app.models import Attempt, Roadmap, StudySession, User

router = APIRouter()


@router.get('/api/v1/dashboard')
def dashboard(db:Session=Depends(get_db),u:User=Depends(current_user)):
 attempts=db.query(Attempt).filter_by(user_id=u.id).order_by(Attempt.submitted_at.desc()).all(); r=db.query(Roadmap).filter_by(user_id=u.id).order_by(Roadmap.created_at.desc()).first(); total=len(r.tasks) if r else 0; done=sum(t.status=='completed' for t in r.tasks) if r else 0; sessions=db.query(StudySession).filter_by(user_id=u.id).all()
 return {'attempt_count':len(attempts),'latest_score':attempts[0].score if attempts else None,'score_trend':[{'date':a.submitted_at.date().isoformat(),'score':a.score} for a in reversed(attempts[:10])],'roadmap_id':r.id if r else None,'roadmap_version':r.version if r else None,'roadmap_completion_percent':round(done*100/total) if total else 0,'study_minutes_total':sum(x.actual_minutes for x in sessions),'study_sessions_count':len(sessions),'next_action':next((t.title for t in r.tasks if t.status!='completed'),'Create a roadmap') if r else 'Complete a diagnostic assessment'}
