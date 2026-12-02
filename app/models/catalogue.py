from datetime import date, datetime
from enum import Enum as PythonEnum
from typing import Optional

from sqlalchemy import Boolean, Date, DateTime, Enum, Float, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base, uid


class Skill(Base):
 __tablename__='skills'
 id:Mapped[str]=mapped_column(String(36),primary_key=True,default=uid); name:Mapped[str]=mapped_column(String(120),unique=True); category:Mapped[str]=mapped_column(String(80),default='core'); base_minutes:Mapped[int]=mapped_column(Integer,default=180); active:Mapped[bool]=mapped_column(Boolean,default=True)

class Resource(Base):
 __tablename__='resources'
 id:Mapped[str]=mapped_column(String(36),primary_key=True,default=uid); title:Mapped[str]=mapped_column(String(240)); url:Mapped[str]=mapped_column(String(1000)); kind:Mapped[str]=mapped_column(String(40)); difficulty:Mapped[str]=mapped_column(String(40),default='beginner'); skill_id:Mapped[Optional[str]]=mapped_column(ForeignKey('skills.id',ondelete='SET NULL')); verified:Mapped[bool]=mapped_column(Boolean,default=False); active:Mapped[bool]=mapped_column(Boolean,default=True)

class Question(Base):
 __tablename__='questions'
 id:Mapped[str]=mapped_column(String(36),primary_key=True,default=uid); prompt:Mapped[str]=mapped_column(Text); options:Mapped[list]=mapped_column(JSON); answer_index:Mapped[int]=mapped_column(Integer); explanation:Mapped[str]=mapped_column(Text); skill_id:Mapped[Optional[str]]=mapped_column(ForeignKey('skills.id',ondelete='SET NULL')); difficulty:Mapped[str]=mapped_column(String(40),default='medium'); active:Mapped[bool]=mapped_column(Boolean,default=True)
