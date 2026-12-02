from datetime import date, datetime
from enum import Enum as PythonEnum
from typing import Optional

from sqlalchemy import Boolean, Date, DateTime, Enum, Float, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base, uid


class Role(str,PythonEnum): student='student'; admin='admin'

class User(Base):
 __tablename__='users'
 id:Mapped[str]=mapped_column(String(36),primary_key=True,default=uid); email:Mapped[str]=mapped_column(String(320),unique=True,index=True); password_hash:Mapped[str]=mapped_column(String(255)); role:Mapped[Role]=mapped_column(Enum(Role),default=Role.student); is_active:Mapped[bool]=mapped_column(Boolean,default=True); created_at:Mapped[datetime]=mapped_column(DateTime,default=datetime.utcnow)

class Profile(Base):
 __tablename__='profiles'
 id:Mapped[str]=mapped_column(String(36),primary_key=True,default=uid); user_id:Mapped[str]=mapped_column(ForeignKey('users.id',ondelete='CASCADE'),unique=True); full_name:Mapped[Optional[str]]=mapped_column(String(160)); college:Mapped[Optional[str]]=mapped_column(String(200)); graduation_year:Mapped[Optional[int]]=mapped_column(Integer); target_role:Mapped[Optional[str]]=mapped_column(String(120)); target_company:Mapped[Optional[str]]=mapped_column(String(120)); deadline:Mapped[Optional[date]]=mapped_column(Date); daily_minutes:Mapped[int]=mapped_column(Integer,default=60)
