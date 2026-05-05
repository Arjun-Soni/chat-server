"""Tests for message service."""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from chat_server.services.message_service import MessageService
from chat_server.database import repositories


@pytest.mark.asyncio
async def test_create_user_joined_message():
    """Test creating a user joined message."""
    msg = MessageService.create_user_joined_message("Alice", "general")
    
    assert msg["type"] == "user_joined"
    assert msg["data"]["username"] == "Alice"
    assert msg["data"]["room_name"] == "general"
    assert "timestamp" in msg["data"]


@pytest.mark.asyncio
async def test_create_user_left_message():
    """Test creating a user left message."""
    msg = MessageService.create_user_left_message("Bob", "general")
    
    assert msg["type"] == "user_left"
    assert msg["data"]["username"] == "Bob"
    assert msg["data"]["room_name"] == "general"


@pytest.mark.asyncio
async def test_create_error_message():
    """Test creating an error message."""
    msg = MessageService.create_error_message("Something went wrong")
    
    assert msg["type"] == "error"
    assert msg["data"]["error"] == "Something went wrong"
    assert "timestamp" in msg["data"]


@pytest.mark.asyncio
async def test_create_history_message():
    """Test creating a history message."""
    messages = [
        {"username": "Alice", "content": "Hello", "timestamp": "2024-01-01T00:00:00"}
    ]
    msg = MessageService.create_history_message(messages, "general")
    
    assert msg["type"] == "history"
    assert msg["data"]["room_name"] == "general"
    assert len(msg["data"]["messages"]) == 1


@pytest.mark.asyncio
async def test_get_room_history_empty(test_session):
    """Test getting history from empty room."""
    room = await repositories.get_or_create_room(test_session, "empty")
    history = await MessageService.get_room_history(test_session, "empty")
    
    assert len(history) == 0


@pytest.mark.asyncio
async def test_get_room_history(test_session):
    """Test getting room message history."""
    user = await repositories.get_or_create_user(test_session, "author")
    room = await repositories.get_or_create_room(test_session, "general")
    
    await repositories.save_message(test_session, user.user_id, room.room_id, "Test message")
    
    history = await MessageService.get_room_history(test_session, "general")
    
    assert len(history) == 1
    assert history[0]["content"] == "Test message"
    assert history[0]["username"] == "author"


@pytest.mark.asyncio
async def test_process_and_save_message(test_session):
    """Test processing and saving a message."""
    await repositories.get_or_create_user(test_session, "author")
    await repositories.get_or_create_room(test_session, "general")
    
    result = await MessageService.process_and_save_message(
        test_session,
        "author",
        "general",
        "Hello world"
    )
    
    assert result is not None
    assert result["type"] == "message"
    assert result["data"]["content"] == "Hello world"
    assert result["data"]["username"] == "author"


@pytest.mark.asyncio
async def test_process_message_nonexistent_user(test_session):
    """Test processing message from nonexistent user fails."""
    await repositories.get_or_create_room(test_session, "general")
    
    result = await MessageService.process_and_save_message(
        test_session,
        "nonexistent",
        "general",
        "Hello"
    )
    
    assert result is None
