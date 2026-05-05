"""Tests for database repositories."""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from chat_server.database import repositories
from chat_server.database.models import UserModel, RoomModel, MessageModel


@pytest.mark.asyncio
async def test_get_or_create_user(test_session):
    """Test creating and retrieving a user."""
    user = await repositories.get_or_create_user(test_session, "testuser")
    
    assert user is not None
    assert user.username == "testuser"
    assert user.is_online is True
    assert user.user_id is not None


@pytest.mark.asyncio
async def test_get_existing_user(test_session):
    """Test retrieving an existing user returns same user."""
    user1 = await repositories.get_or_create_user(test_session, "testuser")
    user2 = await repositories.get_or_create_user(test_session, "testuser")
    
    assert user1.user_id == user2.user_id
    assert user1.username == user2.username


@pytest.mark.asyncio
async def test_get_user_by_username(test_session):
    """Test getting user by username."""
    await repositories.get_or_create_user(test_session, "findme")
    found_user = await repositories.get_user_by_username(test_session, "findme")
    
    assert found_user is not None
    assert found_user.username == "findme"


@pytest.mark.asyncio
async def test_get_nonexistent_user(test_session):
    """Test getting nonexistent user returns None."""
    user = await repositories.get_user_by_username(test_session, "notexist")
    assert user is None


@pytest.mark.asyncio
async def test_set_user_online_status(test_session):
    """Test setting user online status."""
    user = await repositories.get_or_create_user(test_session, "testuser")
    await repositories.set_user_online_status(test_session, user.user_id, False)
    
    updated_user = await repositories.get_user_by_username(test_session, "testuser")
    assert updated_user.is_online is False


@pytest.mark.asyncio
async def test_get_or_create_room(test_session):
    """Test creating and retrieving a room."""
    room = await repositories.get_or_create_room(test_session, "general", "General chat")
    
    assert room is not None
    assert room.room_name == "general"
    assert room.description == "General chat"
    assert room.room_id is not None


@pytest.mark.asyncio
async def test_get_existing_room(test_session):
    """Test retrieving an existing room returns same room."""
    room1 = await repositories.get_or_create_room(test_session, "general")
    room2 = await repositories.get_or_create_room(test_session, "general")
    
    assert room1.room_id == room2.room_id


@pytest.mark.asyncio
async def test_get_room_by_name(test_session):
    """Test getting room by name."""
    await repositories.get_or_create_room(test_session, "findme")
    found_room = await repositories.get_room_by_name(test_session, "findme")
    
    assert found_room is not None
    assert found_room.room_name == "findme"


@pytest.mark.asyncio
async def test_get_all_rooms(test_session):
    """Test getting all rooms."""
    await repositories.get_or_create_room(test_session, "room1")
    await repositories.get_or_create_room(test_session, "room2")
    
    rooms = await repositories.get_all_rooms(test_session)
    assert len(rooms) == 2


@pytest.mark.asyncio
async def test_save_message(test_session):
    """Test saving a message."""
    user = await repositories.get_or_create_user(test_session, "author")
    room = await repositories.get_or_create_room(test_session, "general")
    
    message = await repositories.save_message(
        test_session,
        user.user_id,
        room.room_id,
        "Hello world"
    )
    
    assert message is not None
    assert message.content == "Hello world"
    assert message.user_id == user.user_id
    assert message.room_id == room.room_id


@pytest.mark.asyncio
async def test_get_room_message_history(test_session):
    """Test getting message history."""
    user = await repositories.get_or_create_user(test_session, "author")
    room = await repositories.get_or_create_room(test_session, "general")
    
    await repositories.save_message(test_session, user.user_id, room.room_id, "Message 1")
    await repositories.save_message(test_session, user.user_id, room.room_id, "Message 2")
    await repositories.save_message(test_session, user.user_id, room.room_id, "Message 3")
    
    history = await repositories.get_room_message_history(test_session, room.room_id, limit=50)
    
    assert len(history) == 3
    assert history[0].content == "Message 1"
    assert history[2].content == "Message 3"


@pytest.mark.asyncio
async def test_get_room_message_history_limit(test_session):
    """Test message history respects limit."""
    user = await repositories.get_or_create_user(test_session, "author")
    room = await repositories.get_or_create_room(test_session, "general")
    
    for i in range(10):
        await repositories.save_message(test_session, user.user_id, room.room_id, f"Message {i}")
    
    history = await repositories.get_room_message_history(test_session, room.room_id, limit=5)
    assert len(history) == 5
