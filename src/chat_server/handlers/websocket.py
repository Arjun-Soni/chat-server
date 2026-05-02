"""WebSocket connection handlers."""

import json
import uuid
from typing import Any

from fastapi import APIRouter, Depends, WebSocket, WebSocketDisconnect
from sqlalchemy.ext.asyncio import AsyncSession

from chat_server.database import repositories
from chat_server.database.connection import get_session
from chat_server.logger import logger
from chat_server.services.message_service import MessageService
from chat_server.services.room_manager import room_manager

router = APIRouter()


class WebSocketHandler:
    """Handles a single WebSocket connection."""
    
    def __init__(self, websocket: WebSocket, session: AsyncSession) -> None:
        """Initialize handler."""
        self.websocket = websocket
        self.session = session
        self.client_id: str = str(uuid.uuid4())
        self.username: str | None = None
        self.room_name: str | None = None
        
        logger.info("WebSocket handler created", client_id=self.client_id)
    
    async def __aenter__(self) -> "WebSocketHandler":
        """Accept the WebSocket connection."""
        await self.websocket.accept()
        logger.info("WebSocket accepted", client_id=self.client_id)
        return self
    
    async def __aexit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        """Cleanup on disconnect."""
        if self.username and self.room_name:
            await self._handle_disconnect()
        
        try:
            await self.websocket.close()
        except Exception as e:
            logger.warning(f"Error closing WebSocket: {str(e)}")
        
        logger.info("WebSocket closed", client_id=self.client_id)
    
    async def handle_join_room(self, username: str, room_name: str) -> None:
        """Handle client joining a room."""
        try:
            if len(username) > 50 or len(room_name) > 50:
                await self._send_error("Username/room name too long")
                return
            
            self.username = username
            self.room_name = room_name
            
            user = await repositories.get_or_create_user(self.session, username)
            
            success, other_clients = await room_manager.join_room(
                room_name, self.client_id, self.websocket
            )
            
            if not success:
                await self._send_error("Failed to join room")
                return
            
            history = await MessageService.get_room_history(
                self.session, room_name, limit=50
            )
            history_msg = MessageService.create_history_message(history, room_name)
            await self.websocket.send_json(history_msg)
            
            join_msg = MessageService.create_user_joined_message(username, room_name)
            await self._broadcast_to_room(join_msg, exclude_self=False)
            
            logger.info(
                f"User {username} joined room {room_name}",
                client_id=self.client_id,
            )
            
        except Exception as e:
            logger.error(f"Error in handle_join_room: {str(e)}", exc_info=True)
            await self._send_error(f"Error joining room: {str(e)}")
    
    async def handle_message(self, content: str) -> None:
        """Handle chat message from client."""
        try:
            if not self.username or not self.room_name:
                await self._send_error("Not in a room")
                return
            
            if len(content) > 1000:
                await self._send_error("Message too long (max 1000 chars)")
                return
            
            msg_data = await MessageService.process_and_save_message(
                self.session, self.username, self.room_name, content
            )
            
            if not msg_data:
                await self._send_error("Failed to save message")
                return
            
            await self._broadcast_to_room(msg_data)
            
        except Exception as e:
            logger.error(f"Error in handle_message: {str(e)}", exc_info=True)
            await self._send_error(f"Error sending message: {str(e)}")
    
    async def handle_disconnect(self) -> None:
        """Handle client disconnect."""
        if self.username and self.room_name:
            await self._handle_disconnect()
    
    async def _handle_disconnect(self) -> None:
        """Internal disconnect handler."""
        room_name = self.room_name
        username = self.username
        
        await room_manager.leave_room(self.client_id)
        
        left_msg = MessageService.create_user_left_message(username, room_name)
        await self._broadcast_to_room(left_msg)
        
        logger.info(
            f"User {username} left room {room_name}",
            client_id=self.client_id,
        )
    
    async def _broadcast_to_room(self, message: dict, exclude_self: bool = True) -> None:
        """Broadcast message to all clients in current room."""
        if not self.room_name:
            return
        
        try:
            clients = room_manager.get_room_clients(self.room_name)
            
            exclude_id = self.client_id if exclude_self else None
            
            for client_id, ws in clients.items():
                if exclude_id and client_id == exclude_id:
                    continue
                
                try:
                    await ws.send_json(message)  # type: ignore
                except Exception as e:
                    logger.error(
                        f"Error sending to client {client_id}: {str(e)}",
                        exc_info=False,
                    )
        
        except Exception as e:
            logger.error(f"Error broadcasting: {str(e)}", exc_info=True)
    
    async def _send_error(self, error_msg: str) -> None:
        """Send error message to client."""
        try:
            msg = MessageService.create_error_message(error_msg)
            await self.websocket.send_json(msg)
        except Exception as e:
            logger.error(f"Error sending error message: {str(e)}")


@router.websocket("/ws")
async def websocket_endpoint(
    websocket: WebSocket,
    session: AsyncSession = Depends(get_session),
) -> None:
    """Main WebSocket endpoint."""
    handler = WebSocketHandler(websocket, session)
    
    try:
        async with handler:
            while True:
                try:
                    data = await websocket.receive_json()
                    
                    logger.info(
                        "Received message",
                        client_id=handler.client_id,
                        type=data.get("type"),
                    )
                    
                    msg_type = data.get("type")
                    
                    if msg_type == "join":
                        username = data.get("username", "").strip()
                        room_name = data.get("room_name", "").strip()
                        await handler.handle_join_room(username, room_name)
                    
                    elif msg_type == "message":
                        content = data.get("content", "").strip()
                        await handler.handle_message(content)
                    
                    elif msg_type == "disconnect":
                        await handler.handle_disconnect()
                        break
                    
                    else:
                        logger.warning(f"Unknown message type: {msg_type}")
                
                except WebSocketDisconnect:
                    logger.info("Client disconnected", client_id=handler.client_id)
                    break
                
                except json.JSONDecodeError as e:
                    logger.warning(f"Invalid JSON received: {str(e)}")
                    await handler._send_error("Invalid message format")
                
                except Exception as e:
                    logger.error(f"Error in message loop: {str(e)}", exc_info=True)
                    break
    
    except Exception as e:
        logger.error(f"WebSocket error: {str(e)}", exc_info=True)
