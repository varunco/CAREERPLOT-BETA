from datetime import date, datetime
from enum import Enum as PythonEnum
from typing import Optional

from sqlalchemy import Boolean, Date, DateTime, Enum, Float, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base, uid


class Resume(Base):
 __tablename__='resume_documents'
 id:Mapped[str]=mapped_column(String(36),primary_key=True,default=uid); user_id:Mapped[str]=mapped_column(ForeignKey('users.id',ondelete='CASCADE'),index=True); filename:Mapped[str]=mapped_column(String(255)); storage_path:Mapped[str]=mapped_column(String(1000)); extracted_text:Mapped[Optional[str]]=mapped_column(Text); created_at:Mapped[datetime]=mapped_column(DateTime,default=datetime.utcnow)

class Analysis(Base):
 __tablename__='analyses'
 id:Mapped[str]=mapped_column(String(36),primary_key=True,default=uid); user_id:Mapped[str]=mapped_column(ForeignKey('users.id',ondelete='CASCADE'),index=True); resume_id:Mapped[Optional[str]]=mapped_column(ForeignKey('resume_documents.id',ondelete='SET NULL')); job_description:Mapped[str]=mapped_column(Text); result:Mapped[dict]=mapped_column(JSON); created_at:Mapped[datetime]=mapped_column(DateTime,default=datetime.utcnow)

class Interview(Base):
 __tablename__='interview_sessions'
 id:Mapped[str]=mapped_column(String(36),primary_key=True,default=uid); user_id:Mapped[str]=mapped_column(ForeignKey('users.id',ondelete='CASCADE'),index=True); target_role:Mapped[str]=mapped_column(String(120)); status:Mapped[str]=mapped_column(String(24),default='active'); transcript:Mapped[list]=mapped_column(JSON,default=list); feedback:Mapped[Optional[dict]]=mapped_column(JSON); created_at:Mapped[datetime]=mapped_column(DateTime,default=datetime.utcnow)
