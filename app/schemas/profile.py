from datetime import date
from typing import Optional

from pydantic import BaseModel, EmailStr, Field


class ProfileInput(BaseModel): full_name:Optional[str]=None; college:Optional[str]=None; graduation_year:Optional[int]=Field(default=None,ge=2000,le=2100); target_role:Optional[str]=None; target_company:Optional[str]=None; deadline:Optional[date]=None; daily_minutes:int=Field(default=60,ge=15,le=720)
