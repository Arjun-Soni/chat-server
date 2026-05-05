"""Tests for room manager."""

import pytest
from unittest.mock import AsyncMock, MagicMock

from chat_server.services.room_manager import RoomManager


@pytest.mark.asyncio
async def test_join_room():
    """Test joining a room."""
    manager = RoomManager()
    ws = MagicMock()
    
    success, other_clients = await manager.join_room("general", "client1", ws)
    
    assert success is True
    assert len(other_clients) == 0
    assert manager.get_room_size("general") == 1


@pytest.mark.asyncio
async def test_join_room_with_existing_clients():
    """Test joining a room with existing clients."""
    manager = RoomManager()
    ws1 = MagicMock()
    ws2 = MagicMock()
    
    await manager.join_room("general", "client1", ws1)
    success, other_clients = await manager.join_room("general", "client2", ws2)
    
    assert success is True
    assert "client1" in other_clients
    assert manager.get_room_size("general") == 2


@pytest.mark.asyncio
async def test_leave_room():
    """Test leaving a room."""
    manager = RoomManager()
    ws = MagicMock()
    
    await manager.join_room("general", "client1", ws)
    success, room_name = await manager.leave_room("client1")
    
    assert success is True
    assert room_name == "general"
    assert manager.get_room_size("general") == 0


@pytest.mark.asyncio
async def test_leave_nonexistent_client():
    """Test leaving when client is not in any room."""
    manager = RoomManager()
    success, room_name = await manager.leave_room("nonexistent")
    
    assert success is False
    assert room_name is None


@pytest.mark.asyncio
async def test_get_room_size():
    """Test getting room size."""
    manager = RoomManager()
    ws1 = MagicMock()
    ws2 = MagicMock()
    
    await manager.join_room("general", "client1", ws1)
    await manager.join_room("general", "client2", ws2)
    
    assert manager.get_room_size("general") == 2
    assert manager.get_room_size("nonexistent") == 0


@pytest.mark.asyncio
async def test_get_client_room():
    """Test getting client's current room."""
    manager = RoomManager()
    ws = MagicMock()
    
    await manager.join_room("general", "client1", ws)
    room = manager.get_client_room("client1")
    
    assert room == "general"


@pytest.mark.asyncio
async def test_get_client_room_nonexistent():
    """Test getting room for nonexistent client."""
    manager = RoomManager()
    room = manager.get_client_room("nonexistent")
    
    assert room is None


@pytest.mark.asyncio
async def test_get_all_rooms():
    """Test getting all rooms."""
    manager = RoomManager()
    ws1 = MagicMock()
    ws2 = MagicMock()
    ws3 = MagicMock()
    
    await manager.join_room("general", "client1", ws1)
    await manager.join_room("general", "client2", ws2)
    await manager.join_room("random", "client3", ws3)
    
    rooms = manager.get_all_rooms()
    
    assert len(rooms) == 2
    assert rooms["general"] == 2
    assert rooms["random"] == 1


@pytest.mark.asyncio
async def test_broadcast_to_room():
    """Test broadcasting to a room."""
    manager = RoomManager()
    ws1 = AsyncMock()
    ws2 = AsyncMock()
    
    await manager.join_room("general", "client1", ws1)
    await manager.join_room("general", "client2", ws2)
    
    message = {"type": "message", "content": "Hello"}
    count = await manager.broadcast_to_room("general", message)
    
    assert count == 2


@pytest.mark.asyncio
async def test_broadcast_exclude_self():
    """Test broadcasting while excluding self."""
    manager = RoomManager()
    ws1 = AsyncMock()
    ws2 = AsyncMock()
    
    await manager.join_room("general", "client1", ws1)
    await manager.join_room("general", "client2", ws2)
    
    message = {"type": "message", "content": "Hello"}
    count = await manager.broadcast_to_room("general", message, exclude_client="client1")
    
    assert count == 1


@pytest.mark.asyncio
async def test_room_deleted_when_empty():
    """Test that empty rooms are deleted."""
    manager = RoomManager()
    ws = MagicMock()
    
    await manager.join_room("general", "client1", ws)
    assert "general" in manager.rooms
    
    await manager.leave_room("client1")
    assert "general" not in manager.rooms


@pytest.mark.asyncio
async def test_switch_rooms():
    """Test switching from one room to another."""
    manager = RoomManager()
    ws = MagicMock()
    
    await manager.join_room("general", "client1", ws)
    assert manager.get_room_size("general") == 1
    
    await manager.join_room("random", "client1", ws)
    assert manager.get_room_size("general") == 0
    assert manager.get_room_size("random") == 1
    assert manager.get_client_room("client1") == "random"
