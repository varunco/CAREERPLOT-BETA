from datetime import date, timedelta

from app.models import Roadmap, Resource, Skill, Task


def build_roadmap(db,u,role,deadline,daily,scores):
 budget=max(0,(deadline-date.today()).days*daily*78//100); spent=0; cursor=date.today(); plan=Roadmap(user_id=u.id,target_role=role,change_reason='Initial plan from supplied skill scores',version=1); db.add(plan); db.flush(); ranked=[]
 for s in db.query(Skill).filter_by(active=True).all():
  score=max(0,min(100,float(scores.get(s.name,50)))); relevance=.8 if any(x in role.lower() for x in ('software','developer','engineer')) else .5; priority=.5*(100-score)/100+.35*relevance+.15*.5; ranked.append((priority,s))
 for priority,s in sorted(ranked,key=lambda z:z[0],reverse=True):
  mins=min(s.base_minutes,max(30,daily*2))
  if spent+mins>budget: continue
  spent+=mins; cursor+=timedelta(days=max(1,(mins+daily-1)//daily)); res=db.query(Resource).filter_by(skill_id=s.id,active=True,verified=True).first(); db.add(Task(roadmap_id=plan.id,skill_id=s.id,title=f'Study and practice {s.name}',due_date=min(cursor,deadline),estimated_minutes=mins,priority=priority,resource_url=res.url if res else None))
 db.commit(); db.refresh(plan); return plan
