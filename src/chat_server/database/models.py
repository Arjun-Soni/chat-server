"""SQLAlchemy ORM models."""

from datetime import datetime

from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

Base = declarative_base()


class UserModel(Base):
    """Users table."""
    __tablename__ = "users"
    
    user_id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    is_online = Column(Boolean, default=False, nullable=False)
    
    messages = relationship("MessageModel", back_populates="user", cascade="all, delete-orphan")


class RoomModel(Base):
    """Rooms table."""
    __tablename__ = "rooms"
    
    room_id = Column(Integer, primary_key=True, index=True)
    room_name = Column(String(50), unique=True, index=True, nullable=False)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    messages = relationship("MessageModel", back_populates="room", cascade="all, delete-orphan")


class MessageModel(Base):
    """Messages table."""
    __tablename__ = "messages"
    
    message_id = Column(Integer, primary_key=True, index=True)
    content = Column(Text, nullable=False)
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    room_id = Column(Integer, ForeignKey("rooms.room_id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    
    user = relationship("UserModel", back_populates="messages")
    room = relationship("RoomModel", back_populates="messages")
