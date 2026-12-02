from datetime import date
from typing import Optional

from pydantic import BaseModel, EmailStr, Field


class Answer(BaseModel): question_id:str; answer_index:int=Field(ge=0)

class AssessmentInput(BaseModel): answers:list[Answer]=Field(min_length=1,max_length=100)
