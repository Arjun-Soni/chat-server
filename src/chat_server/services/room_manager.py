"""Room and client connection management."""

from typing import Set

from chat_server.logger import logger


class RoomManager:
    """Manages connected clients in rooms."""
    
    def __init__(self) -> None:
        """Initialize room manager."""
        self.rooms: dict[str, dict[str, object]] = {}
        self.client_rooms: dict[str, str] = {}
        logger.info("RoomManager initialized")
    
    async def join_room(self, room_name: str, client_id: str, websocket: object) -> tuple[bool, Set[str]]:
        """Add client to a room."""
        if room_name not in self.rooms:
            self.rooms[room_name] = {}
            logger.info(f"Created room: {room_name}")
        
        if client_id in self.client_rooms:
            old_room = self.client_rooms[client_id]
            if old_room != room_name:
                await self.leave_room(client_id)
        
        self.rooms[room_name][client_id] = websocket
        self.client_rooms[client_id] = room_name
        
        other_clients = set(cid for cid in self.rooms[room_name].keys() if cid != client_id)
        
        logger.info(
            f"Client {client_id} joined room {room_name}",
            room_size=len(self.rooms[room_name]),
        )
        
        return True, other_clients
    
    async def leave_room(self, client_id: str) -> tuple[bool, str | None]:
        """Remove client from their room."""
        if client_id not in self.client_rooms:
            return False, None
        
        room_name = self.client_rooms[client_id]
        
        if room_name in self.rooms and client_id in self.rooms[room_name]:
            del self.rooms[room_name][client_id]
            logger.info(
                f"Client {client_id} left room {room_name}",
                room_size=len(self.rooms[room_name]),
            )
            
            if len(self.rooms[room_name]) == 0:
                del self.rooms[room_name]
                logger.info(f"Deleted empty room: {room_name}")
        
        del self.client_rooms[client_id]
        
        return True, room_name
    
    async def broadcast_to_room(self, room_name: str, message: dict, exclude_client: str | None = None) -> int:
        """Send message to all clients in a room."""
        if room_name not in self.rooms:
            return 0
        
        clients = []
        for client_id, ws in self.rooms[room_name].items():
            if exclude_client and client_id == exclude_client:
                continue
            clients.append((client_id, ws))
        
        logger.info(
            f"Broadcasting to {len(clients)} clients in {room_name}",
            message_type=message.get("type", "unknown"),
        )
        
        return len(clients)
    
    def get_room_clients(self, room_name: str) -> dict[str, object]:
        """Get all WebSocket connections in a room."""
        return self.rooms.get(room_name, {}).copy()
    
    def get_client_room(self, client_id: str) -> str | None:
        """Get room a client is currently in."""
        return self.client_rooms.get(client_id)
    
    def get_room_size(self, room_name: str) -> int:
        """Get number of clients in a room."""
        return len(self.rooms.get(room_name, {}))
    
    def get_all_rooms(self) -> dict[str, int]:
        """Get all rooms and their member count."""
        return {room: len(clients) for room, clients in self.rooms.items()}


room_manager = RoomManager()
