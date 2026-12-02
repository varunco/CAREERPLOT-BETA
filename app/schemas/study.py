from datetime import date
from typing import Optional

from pydantic import BaseModel, EmailStr, Field


class StudySessionInput(BaseModel):
 task_id:Optional[str]=None
 planned_minutes:int=Field(default=0,ge=0,le=720)
 actual_minutes:int=Field(ge=1,le=720)
 reflection:Optional[str]=Field(default=None,max_length=2000)

class GuideOut(BaseModel):
 focus:list[str]
 practice_steps:list[str]
 timebox_minutes:int=Field(ge=5,le=720)
 reason:str
 resource_ids:list[str]
 source:str
