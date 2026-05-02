"""Pydantic models for data validation."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class UserBase(BaseModel):
    """Base user model."""
    username: str = Field(..., min_length=1, max_length=50)
    
    class Config:
        from_attributes = True


class User(UserBase):
    """User response model."""
    user_id: int
    created_at: datetime
    is_online: bool


class RoomBase(BaseModel):
    """Base room model."""
    room_name: str = Field(..., min_length=1, max_length=50)
    description: Optional[str] = Field(None, max_length=200)
    
    class Config:
        from_attributes = True


class Room(RoomBase):
    """Room response model."""
    room_id: int
    created_at: datetime
    member_count: int = 0


class MessageBase(BaseModel):
    """Base message model."""
    content: str = Field(..., min_length=1, max_length=1000)
    
    class Config:
        from_attributes = True


class Message(MessageBase):
    """Message response model."""
    message_id: int
    user_id: int
    room_id: int
    username: str
    created_at: datetime


class WSMessageJoin(BaseModel):
    """WebSocket join message."""
    type: str = "join"
    username: str = Field(..., min_length=1, max_length=50)
    room_name: str = Field(..., min_length=1, max_length=50)


class WSMessageSend(BaseModel):
    """WebSocket send message."""
    type: str = "message"
    content: str = Field(..., min_length=1, max_length=1000)
    room_name: str


class WSMessageLeave(BaseModel):
    """WebSocket leave message."""
    type: str = "leave"
    room_name: str


class WSServerMessage(BaseModel):
    """Server response message."""
    type: str
    data: dict
    timestamp: datetime = Field(default_factory=datetime.utcnow)
