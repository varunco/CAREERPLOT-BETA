from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

import os
from typing import Optional
from fastapi.security import OAuth2PasswordRequestForm
from app.core.config import settings
from app.core.database import get_db
from app.core.security import current_user, make_token, pwd
from app.models import Profile, Role, User
from app.schemas import Login, Signup

router = APIRouter()


@router.post('/api/v1/auth/signup',status_code=201)
def signup(x:Signup,db:Session=Depends(get_db)):
 email=str(x.email).lower()
 if db.query(User).filter_by(email=email).first(): raise HTTPException(409,'Email already registered')
 u=User(email=email,password_hash=pwd.hash(x.password),role=Role.student); db.add(u); db.flush(); db.add(Profile(user_id=u.id)); db.commit(); return {'id':u.id,'email':u.email,'role':u.role.value}

@router.post('/api/v1/auth/login')
def login(x:Login,db:Session=Depends(get_db)):
 u=db.query(User).filter_by(email=str(x.email).lower()).first()
 if not u or not pwd.verify(x.password,u.password_hash): raise HTTPException(401,'Incorrect email or password')
 return {'access_token':make_token(u),'token_type':'bearer'}

@router.post('/api/v1/auth/token')
def login_form(form:OAuth2PasswordRequestForm=Depends(),db:Session=Depends(get_db)):
 u=db.query(User).filter_by(email=form.username.strip().lower()).first()
 if not u or not pwd.verify(form.password,u.password_hash): raise HTTPException(401,'Incorrect email or password')
 return {'access_token':make_token(u),'token_type':'bearer'}

@router.get('/api/v1/auth/me')
def me(u:User=Depends(current_user)): return {'id':u.id,'email':u.email,'role':u.role.value}

@router.post('/api/v1/admin/bootstrap',status_code=201)
def bootstrap(x:Signup,secret:Optional[str]=None,db:Session=Depends(get_db)):
 expected=os.getenv('ADMIN_BOOTSTRAP_SECRET')
 if not expected or secret!=expected: raise HTTPException(403,'Valid bootstrap secret required')
 if db.query(User).filter_by(role=Role.admin).first(): raise HTTPException(409,'Admin already exists')
 u=User(email=str(x.email).lower(),password_hash=pwd.hash(x.password),role=Role.admin); db.add(u); db.commit(); return {'id':u.id,'email':u.email,'role':'admin'}
