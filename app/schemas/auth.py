from datetime import date
from typing import Optional

from pydantic import BaseModel, EmailStr, Field


class Signup(BaseModel): email:EmailStr; password:str=Field(min_length=10,max_length=128)

class Login(BaseModel): email:EmailStr; password:str
