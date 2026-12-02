from datetime import date
from typing import Optional

from pydantic import BaseModel, EmailStr, Field


class JDInput(BaseModel): job_description:str=Field(min_length=30,max_length=30000); resume_id:Optional[str]=None

class InterviewInput(BaseModel): target_role:str=Field(min_length=2,max_length=120)

class InterviewReply(BaseModel): answer:str=Field(min_length=1,max_length=8000)
