from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from sqlalchemy import text
from app.core.database import get_db

router = APIRouter()


@router.get('/health/live')
def live(): return {'status':'alive'}

@router.get('/health/ready')
def ready(db:Session=Depends(get_db)):
 try: db.execute(text('SELECT 1')); return {'status':'ready'}
 except Exception: raise HTTPException(503,'Database unavailable')
