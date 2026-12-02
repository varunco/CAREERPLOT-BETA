from datetime import date, datetime
from enum import Enum as PythonEnum
from typing import Optional

from sqlalchemy import Boolean, Date, DateTime, Enum, Float, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base, uid


class Attempt(Base):
 __tablename__='attempts'
 id:Mapped[str]=mapped_column(String(36),primary_key=True,default=uid); user_id:Mapped[str]=mapped_column(ForeignKey('users.id',ondelete='CASCADE'),index=True); submitted_at:Mapped[datetime]=mapped_column(DateTime,default=datetime.utcnow); score:Mapped[float]=mapped_column(Float); total:Mapped[int]=mapped_column(Integer); details:Mapped[list]=mapped_column(JSON)

class Roadmap(Base):
 __tablename__='roadmaps'
 id:Mapped[str]=mapped_column(String(36),primary_key=True,default=uid); user_id:Mapped[str]=mapped_column(ForeignKey('users.id',ondelete='CASCADE'),index=True); version:Mapped[int]=mapped_column(Integer,default=1); target_role:Mapped[str]=mapped_column(String(120)); change_reason:Mapped[str]=mapped_column(String(300)); created_at:Mapped[datetime]=mapped_column(DateTime,default=datetime.utcnow); tasks:Mapped[list['Task']]=relationship(back_populates='roadmap',cascade='all,delete-orphan')

class Task(Base):
 __tablename__='roadmap_tasks'
 id:Mapped[str]=mapped_column(String(36),primary_key=True,default=uid); roadmap_id:Mapped[str]=mapped_column(ForeignKey('roadmaps.id',ondelete='CASCADE'),index=True); skill_id:Mapped[Optional[str]]=mapped_column(ForeignKey('skills.id',ondelete='SET NULL')); title:Mapped[str]=mapped_column(String(240)); due_date:Mapped[Optional[date]]=mapped_column(Date); estimated_minutes:Mapped[int]=mapped_column(Integer); priority:Mapped[float]=mapped_column(Float); status:Mapped[str]=mapped_column(String(24),default='pending'); resource_url:Mapped[Optional[str]]=mapped_column(String(1000)); roadmap:Mapped[Roadmap]=relationship(back_populates='tasks')
