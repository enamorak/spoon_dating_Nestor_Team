from sqlalchemy import Column, Integer, String, Text, Boolean, ForeignKey, DateTime, UniqueConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime
from app.models.database import Base


class DBUser(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email_hash = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    encrypted_name = Column(Text)
    hashed_age_range = Column(String)
    hashed_personality_type = Column(String)  # Для AI matching
    encrypted_bio = Column(Text)
    encrypted_photo_url = Column(Text)
    encrypted_match_preferences = Column(Text)  # Зашифрованные предпочтения подбора

    # Relationships
    swipes_made = relationship("DBSwipe", foreign_keys="DBSwipe.swiper_id", back_populates="swiper")
    swipes_received = relationship("DBSwipe", foreign_keys="DBSwipe.swiped_id", back_populates="swiped")


class DBSwipe(Base):
    __tablename__ = "swipes"

    id = Column(Integer, primary_key=True, index=True)
    swiper_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    swiped_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    is_like = Column(Boolean, nullable=False, default=False)
    is_match = Column(Boolean, nullable=False, default=False)  # True если взаимный лайк
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    swiper = relationship("DBUser", foreign_keys=[swiper_id], back_populates="swipes_made")
    swiped = relationship("DBUser", foreign_keys=[swiped_id], back_populates="swipes_received")

    # Уникальность: один пользователь может свайпнуть другого только один раз
    __table_args__ = (
        UniqueConstraint('swiper_id', 'swiped_id', name='uq_swiper_swiped'),
    )


class DBReport(Base):
    __tablename__ = "reports"

    id = Column(Integer, primary_key=True, index=True)
    reporter_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    reported_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    encrypted_reason = Column(Text)  # Зашифрованная причина жалобы
    created_at = Column(DateTime(timezone=True), server_default=func.now())


# Pydantic схемы для входящих данных
class UserRegistration(BaseModel):
    email: EmailStr
    password: str

    class Config:
        from_attributes = True


class UserProfileCreation(BaseModel):
    name: str
    age: int
    bio: Optional[str] = None
    photo_url: Optional[str] = None

    class Config:
        from_attributes = True


class MatchPreferences(BaseModel):
    min_age: int
    max_age: int

    class Config:
        from_attributes = True


class SwipeAction(BaseModel):
    swiped_user_id: int
    is_like: bool

    class Config:
        from_attributes = True


class ReportRequest(BaseModel):
    reported_user_id: int
    reason: str

    class Config:
        from_attributes = True


# Pydantic схема для возврата минимальных данных при подборе
class MatchSuggestion(BaseModel):
    id: int
    name: str
    photo_url: Optional[str] = None
    bio: Optional[str] = None

    class Config:
        from_attributes = True


# Pydantic схема для мэтчей
class Match(BaseModel):
    id: int
    user_id: int
    name: str
    photo_url: Optional[str] = None
    matched_at: datetime

    class Config:
        from_attributes = True


# Pydantic схема для сообщений чата
class ChatMessage(BaseModel):
    id: int
    sender_id: int
    receiver_id: int
    encrypted_message: str
    created_at: datetime

    class Config:
        from_attributes = True
