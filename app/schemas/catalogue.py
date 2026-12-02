from datetime import date
from typing import Optional

from pydantic import BaseModel, EmailStr, Field


class ResourceInput(BaseModel): title:str; url:str; kind:str; difficulty:str='beginner'; skill_id:Optional[str]=None; verified:bool=False; active:bool=True

class QuestionInput(BaseModel): prompt:str; options:list[str]=Field(min_length=2,max_length=8); answer_index:int=Field(ge=0); explanation:str; skill_id:Optional[str]=None; difficulty:str='medium'; active:bool=True
