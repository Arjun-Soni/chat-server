"""Data access layer."""

from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from chat_server.database.models import MessageModel, RoomModel, UserModel


async def get_or_create_user(session: AsyncSession, username: str) -> UserModel:
    """Get or create user by username."""
    stmt = select(UserModel).where(UserModel.username == username)
    result = await session.execute(stmt)
    user = result.scalar_one_or_none()
    
    if user:
        return user
    
    new_user = UserModel(username=username, is_online=True)
    session.add(new_user)
    await session.commit()
    await session.refresh(new_user)
    return new_user


async def get_user_by_username(session: AsyncSession, username: str) -> UserModel | None:
    """Get user by username."""
    stmt = select(UserModel).where(UserModel.username == username)
    result = await session.execute(stmt)
    return result.scalar_one_or_none()


async def set_user_online_status(session: AsyncSession, user_id: int, is_online: bool) -> None:
    """Update user online status."""
    stmt = select(UserModel).where(UserModel.user_id == user_id)
    result = await session.execute(stmt)
    user = result.scalar_one_or_none()
    
    if user:
        user.is_online = is_online
        await session.commit()


async def get_or_create_room(session: AsyncSession, room_name: str, description: str | None = None) -> RoomModel:
    """Get or create room by name."""
    stmt = select(RoomModel).where(RoomModel.room_name == room_name)
    result = await session.execute(stmt)
    room = result.scalar_one_or_none()
    
    if room:
        return room
    
    new_room = RoomModel(room_name=room_name, description=description)
    session.add(new_room)
    await session.commit()
    await session.refresh(new_room)
    return new_room


async def get_room_by_name(session: AsyncSession, room_name: str) -> RoomModel | None:
    """Get room by name."""
    stmt = select(RoomModel).where(RoomModel.room_name == room_name)
    result = await session.execute(stmt)
    return result.scalar_one_or_none()


async def get_all_rooms(session: AsyncSession) -> list[RoomModel]:
    """Get all rooms."""
    stmt = select(RoomModel)
    result = await session.execute(stmt)
    return result.scalars().all()


async def save_message(session: AsyncSession, user_id: int, room_id: int, content: str) -> MessageModel:
    """Save a message to database."""
    message = MessageModel(user_id=user_id, room_id=room_id, content=content)
    session.add(message)
    await session.commit()
    await session.refresh(message)
    return message


async def get_room_message_history(session: AsyncSession, room_id: int, limit: int = 50) -> list[MessageModel]:
    """Get recent messages from a room."""
    stmt = (
        select(MessageModel)
        .where(MessageModel.room_id == room_id)
        .order_by(desc(MessageModel.created_at))
        .limit(limit)
    )
    result = await session.execute(stmt)
    messages = result.scalars().all()
    return list(reversed(messages))
