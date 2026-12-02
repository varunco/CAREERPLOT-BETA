from datetime import date, datetime
from enum import Enum as PythonEnum
from typing import Optional

from sqlalchemy import Boolean, Date, DateTime, Enum, Float, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base, uid


class StudySession(Base):
 __tablename__='study_sessions'
 id:Mapped[str]=mapped_column(String(36),primary_key=True,default=uid)
 user_id:Mapped[str]=mapped_column(ForeignKey('users.id',ondelete='CASCADE'),index=True)
 task_id:Mapped[Optional[str]]=mapped_column(ForeignKey('roadmap_tasks.id',ondelete='SET NULL'),index=True)
 planned_minutes:Mapped[int]=mapped_column(Integer,default=0)
 actual_minutes:Mapped[int]=mapped_column(Integer)
 reflection:Mapped[Optional[str]]=mapped_column(Text)
 created_at:Mapped[datetime]=mapped_column(DateTime,default=datetime.utcnow)

class StudyGuidance(Base):
 __tablename__='study_guidance'
 id:Mapped[str]=mapped_column(String(36),primary_key=True,default=uid)
 user_id:Mapped[str]=mapped_column(ForeignKey('users.id',ondelete='CASCADE'),index=True)
 roadmap_id:Mapped[str]=mapped_column(ForeignKey('roadmaps.id',ondelete='CASCADE'),index=True)
 payload:Mapped[dict]=mapped_column(JSON)
 created_at:Mapped[datetime]=mapped_column(DateTime,default=datetime.utcnow)
