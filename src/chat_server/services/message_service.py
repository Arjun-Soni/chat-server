"""Message handling and processing service."""

from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession

from chat_server.database import repositories
from chat_server.logger import logger


class MessageService:
    """Service for message processing."""
    
    @staticmethod
    async def process_and_save_message(session: AsyncSession, username: str, room_name: str, content: str) -> dict | None:
        """Process and save a message to database."""
        try:
            user = await repositories.get_user_by_username(session, username)
            if not user:
                logger.warning(f"User {username} not found when sending message")
                return None
            
            room = await repositories.get_or_create_room(session, room_name)
            
            message_model = await repositories.save_message(session, user.user_id, room.room_id, content)
            
            broadcast_msg = {
                "type": "message",
                "data": {
                    "message_id": message_model.message_id,
                    "username": username,
                    "content": content,
                    "room_name": room_name,
                    "timestamp": message_model.created_at.isoformat(),
                },
            }
            
            logger.info(
                "Message saved",
                message_id=message_model.message_id,
                user=username,
                room=room_name,
            )
            
            return broadcast_msg
            
        except Exception as e:
            logger.error(f"Error processing message: {str(e)}", exc_info=True)
            return None
    
    @staticmethod
    async def get_room_history(session: AsyncSession, room_name: str, limit: int = 50) -> list[dict]:
        """Get message history for a room."""
        try:
            room = await repositories.get_room_by_name(session, room_name)
            if not room:
                return []
            
            messages = await repositories.get_room_message_history(session, room.room_id, limit)
            
            return [
                {
                    "message_id": msg.message_id,
                    "username": msg.user.username,
                    "content": msg.content,
                    "timestamp": msg.created_at.isoformat(),
                }
                for msg in messages
            ]
            
        except Exception as e:
            logger.error(f"Error getting room history: {str(e)}", exc_info=True)
            return []
    
    @staticmethod
    def create_user_joined_message(username: str, room_name: str) -> dict:
        """Create a 'user joined' system message."""
        return {
            "type": "user_joined",
            "data": {
                "username": username,
                "room_name": room_name,
                "message": f"{username} joined the room",
                "timestamp": datetime.utcnow().isoformat(),
            },
        }
    
    @staticmethod
    def create_user_left_message(username: str, room_name: str) -> dict:
        """Create a 'user left' system message."""
        return {
            "type": "user_left",
            "data": {
                "username": username,
                "room_name": room_name,
                "message": f"{username} left the room",
                "timestamp": datetime.utcnow().isoformat(),
            },
        }
    
    @staticmethod
    def create_error_message(error: str) -> dict:
        """Create an error message."""
        return {
            "type": "error",
            "data": {
                "error": error,
                "timestamp": datetime.utcnow().isoformat(),
            },
        }
    
    @staticmethod
    def create_history_message(messages: list[dict], room_name: str) -> dict:
        """Create a message history response."""
        return {
            "type": "history",
            "data": {
                "room_name": room_name,
                "messages": messages,
                "timestamp": datetime.utcnow().isoformat(),
            },
        }
