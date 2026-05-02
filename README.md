# Chat Server

Production-grade real-time WebSocket chat application built with FastAPI, SQLAlchemy, and async Python.

## Features

- **Real-time Messaging**: WebSocket-based bidirectional communication
- **Room Support**: Organize conversations into isolated rooms
- **Message History**: Persistent storage with SQLAlchemy ORM
- **Connection Pooling**: Database connection pooling for efficiency
- **Structured Logging**: JSON-formatted logs for production monitoring
- **REST API**: Query rooms, members, and server health
- **Professional Web Client**: Responsive HTML5 frontend

## Project Structure

```
chat-server/
├── src/chat_server/
│   ├── main.py                   # FastAPI application entry point
│   ├── config.py                 # Configuration management
│   ├── logger.py                 # Structured logging setup
│   ├── models/schemas.py         # Pydantic validation models
│   ├── database/
│   │   ├── models.py             # SQLAlchemy ORM models
│   │   ├── connection.py         # Connection pooling and session management
│   │   └── repositories.py       # Data access layer
│   ├── services/
│   │   ├── room_manager.py       # In-memory room tracking
│   │   └── message_service.py    # Message business logic
│   └── handlers/websocket.py     # WebSocket connection handling
├── static/
│   ├── index.html                # Web client
│   ├── css/style.css             # Styling
│   └── js/chat.js                # Client-side logic
├── requirements.txt              # Dependencies
├── .env.example                  # Environment template
└── README.md                     # This file
```

## Quick Start

### Prerequisites
- Python 3.11+
- PostgreSQL (SQLite supported for development)

### Installation

1. Create and activate virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Configure environment:
```bash
cp .env.example .env
# Edit .env with your database configuration
```

4. Start the server:
```bash
python -m uvicorn src.chat_server.main:app --reload --host 0.0.0.0 --port 8000
```

5. Access the application:
- Web Client: http://localhost:8000
- API Documentation: http://localhost:8000/docs

## API Reference

### WebSocket Endpoint

**URL**: `ws://localhost:8000/ws`

**Message Format**:
```json
{
  "type": "join|message|leave",
  "username": "string",
  "room_name": "string",
  "content": "string"
}
```

### REST API

**List Rooms**
```
GET /api/rooms
Response: {
  "rooms": [{"name": "general", "members": 5}],
  "total_rooms": 1
}
```

**Get Room Info**
```
GET /api/rooms/{room_name}
Response: {
  "room_name": "general",
  "members": 5,
  "status": "active"
}
```

**Health Check**
```
GET /api/health
Response: {"status": "healthy", "version": "1.0.0"}
```

## Architecture

### Core Components

- **WebSocket Handler**: Manages connection lifecycle and message routing
- **Room Manager**: Tracks connected clients per room (in-memory)
- **Message Service**: Handles message processing and validation
- **Repository Pattern**: Centralized database query layer
- **Async Architecture**: Non-blocking I/O for high concurrency

### Technology Stack

- **FastAPI 0.104.1**: ASGI web framework
- **SQLAlchemy 2.0.23**: ORM with async support
- **asyncpg 0.29.0**: Async PostgreSQL driver
- **Pydantic 2.5.0**: Data validation
- **structlog 23.3.0**: Structured logging
- **Python 3.11+**: Latest language features
## Configuration

Environment variables in `.env`:

```
APP_NAME=Chat Server
APP_VERSION=1.0.0
DEBUG=false
HOST=0.0.0.0
PORT=8000
DATABASE_URL=postgresql+asyncpg://user:password@localhost/chatdb
LOG_LEVEL=INFO
```

## Deployment

### Production Setup

1. Set `DEBUG=false` in `.env`
2. Use PostgreSQL with asyncpg driver (not SQLite)
3. Configure Uvicorn workers based on CPU cores:
```bash
uvicorn src.chat_server.main:app --host 0.0.0.0 --port 8000 --workers 4
```
4. Use reverse proxy (nginx) for SSL/TLS termination
5. Monitor structured JSON logs

## License

MIT
