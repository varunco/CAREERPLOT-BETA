from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from pathlib import Path
import re
from fastapi import File, UploadFile
from app.core.config import settings
from app.core.database import get_db, uid
from app.core.security import current_user
from app.models import Analysis, Resume, Skill, User
from app.schemas import JDInput

router = APIRouter()


@router.post('/api/v1/resumes',status_code=201)
async def upload_resume(file:UploadFile=File(...),db:Session=Depends(get_db),u:User=Depends(current_user)):
 ext=Path(file.filename or '').suffix.lower()
 if ext not in {'.pdf','.docx','.txt'}: raise HTTPException(415,'Use PDF, DOCX or TXT')
 data=await file.read(settings.max_upload_mb*1024*1024+1)
 if len(data)>settings.max_upload_mb*1024*1024: raise HTTPException(413,'File exceeds upload limit')
 folder=Path(settings.upload_dir)/u.id; folder.mkdir(parents=True,exist_ok=True); path=folder/(uid()+ext); path.write_bytes(data); extracted=None
 try:
  if ext=='.txt': extracted=data.decode('utf-8',errors='replace')[:50000]
  elif ext=='.docx':
   from docx import Document
   import io
   extracted='\n'.join(p.text for p in Document(io.BytesIO(data)).paragraphs)[:50000]
  else:
   import fitz
   extracted='\n'.join(p.get_text() for p in fitz.open(stream=data,filetype='pdf'))[:50000]
 except Exception: extracted=None
 d=Resume(user_id=u.id,filename=Path(file.filename or 'resume').name,storage_path=str(path),extracted_text=extracted); db.add(d); db.commit(); db.refresh(d); return {'id':d.id,'filename':d.filename,'text_extracted':bool(extracted),'created_at':d.created_at}

@router.get('/api/v1/resumes')
def resumes(db:Session=Depends(get_db),u:User=Depends(current_user)): return [{'id':d.id,'filename':d.filename,'created_at':d.created_at} for d in db.query(Resume).filter_by(user_id=u.id).all()]

@router.delete('/api/v1/resumes/{rid}',status_code=204)
def delete_resume(rid:str,db:Session=Depends(get_db),u:User=Depends(current_user)):
 d=db.query(Resume).filter_by(id=rid,user_id=u.id).first()
 if not d: raise HTTPException(404,'Resume not found')
 Path(d.storage_path).unlink(missing_ok=True); db.delete(d); db.commit()

@router.post('/api/v1/analysis')
def analyze(x:JDInput,db:Session=Depends(get_db),u:User=Depends(current_user)):
 resume=''
 if x.resume_id:
  d=db.query(Resume).filter_by(id=x.resume_id,user_id=u.id).first()
  if not d: raise HTTPException(404,'Resume not found')
  resume=d.extracted_text or ''
 rows=[]
 for s in db.query(Skill).filter_by(active=True).all():
  pat=r'(?<!\w)'+re.escape(s.name.lower())+r'(?!\w)'; req=bool(re.search(pat,x.job_description.lower())); matched=bool(re.search(pat,resume.lower())); rows.append({'skill':s.name,'required':req,'match':matched,'gap':req and not matched})
 required=[r for r in rows if r['required']]; result={'skills':rows,'match_percent':round(sum(r['match'] for r in required)*100/len(required)) if required else None,'caveat':'Dictionary matching is a basic signal, not semantic AI.'}; a=Analysis(user_id=u.id,resume_id=x.resume_id,job_description=x.job_description,result=result); db.add(a); db.commit(); result['analysis_id']=a.id; return result
