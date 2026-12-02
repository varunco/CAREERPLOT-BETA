from datetime import date
from typing import Optional

from pydantic import BaseModel, EmailStr, Field


class PlanInput(BaseModel): target_role:str=Field(min_length=2,max_length=120); deadline:date; daily_minutes:int=Field(ge=15,le=720); scores:dict[str,float]=Field(default_factory=dict)

class TaskInput(BaseModel): status:str=Field(pattern='^(pending|in_progress|completed)$')
