# Quick Reference Guide

Fast lookup for common tasks.

## 🚀 Getting Started (Choose One)

### Option 1: Local Development (No Docker)
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
python -m uvicorn src.chat_server.main:app --reload --host 0.0.0.0 --port 8000
```
Access: http://localhost:8000

### Option 2: Docker Development
```bash
docker-compose up
```
Access: http://localhost:8000

### Option 3: Production Docker
```bash
docker build -t chatserver:1.0.0 .
docker run -p 8000:8000 \
  -e DATABASE_URL="postgresql+asyncpg://user:pass@host/db" \
  -e DEBUG=false \
  chatserver:1.0.0
```

## 🧪 Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src/chat_server tests/

# Watch mode (auto-rerun)
pytest-watch

# Specific test file
pytest tests/test_api.py -v
```

## 📝 Code Quality

```bash
# Format code
black src/ tests/

# Lint
ruff check src/ tests/

# Type check
mypy src/chat_server

# Run all checks
black src/ tests/ && ruff check src/ tests/ && mypy src/chat_server && pytest
```

## 📚 Documentation

| File | Purpose |
|------|---------|
| README.md | User guide & quick start |
| PROJECT_SUMMARY.md | Project overview |
| CONTRIBUTING.md | Developer guide |
| DEPLOYMENT.md | Production deployment |
| TESTING.md | Testing guide |
| CHANGELOG.md | Version history |
| RELEASE_CHECKLIST.md | Pre-release checklist |

## 🐳 Docker Commands

```bash
# Build image
docker build -t chatserver:1.0.0 .

# Run container
docker run -p 8000:8000 chatserver:1.0.0

# Docker Compose start
docker-compose up

# Docker Compose stop
docker-compose down

# View logs
docker-compose logs -f app

# Rebuild containers
docker-compose up -d --build

# Execute command in container
docker exec -it chatserver bash
```

## 📂 Project Structure

```
src/chat_server/        # Main application
├── main.py             # FastAPI app
├── config.py           # Configuration
├── logger.py           # Logging setup
├── models/             # Data validation
├── database/           # Database layer
├── services/           # Business logic
└── handlers/           # WebSocket handler

static/                 # Frontend
├── index.html
├── css/style.css
└── js/chat.js

tests/                  # Unit tests (60+)
├── conftest.py
├── test_config.py
├── test_api.py
├── test_repositories.py
├── test_message_service.py
└── test_room_manager.py
```

## 🔌 WebSocket Messages

### Client → Server

**Join Room**
```json
{
  "type": "join_room",
  "room_name": "general",
  "username": "john_doe"
}
```

**Send Message**
```json
{
  "type": "send_message",
  "content": "Hello everyone!"
}
```

**Leave Room**
```json
{
  "type": "leave_room"
}
```

### Server → Client

**Message**
```json
{
  "type": "message",
  "username": "jane_doe",
  "content": "Hello back!",
  "timestamp": "2024-01-15T10:30:45Z"
}
```

**User Joined**
```json
{
  "type": "user_joined",
  "username": "john_doe",
  "user_count": 5
}
```

**History**
```json
{
  "type": "history",
  "messages": [
    {
      "username": "user1",
      "content": "Earlier message",
      "timestamp": "2024-01-15T10:20:00Z"
    }
  ]
}
```

## 🌐 REST API Endpoints

```bash
# Get server status
curl http://localhost:8000/api/health

# List all rooms
curl http://localhost:8000/api/rooms

# Get room details
curl http://localhost:8000/api/rooms/general

# API docs (Swagger UI)
curl http://localhost:8000/docs

# OpenAPI schema
curl http://localhost:8000/openapi.json
```

## 🔧 Common Tasks

### Add a New Endpoint

1. Add Pydantic model in `models/schemas.py`
2. Add handler in `main.py`
3. Add test in `tests/test_api.py`
4. Run: `pytest tests/test_api.py`

### Fix Code Style Issues

```bash
black src/
ruff check --fix src/
```

### Debug with Print

```python
import logging
logger = structlog.get_logger()
logger.info("Debug message", key=value)
```

### Run Specific Test

```bash
pytest tests/test_api.py::test_health_check -v
```

### Check Test Coverage

```bash
pytest --cov=src/chat_server --cov-report=html tests/
```

### View HTML Coverage Report

```bash
# After running pytest with --cov-report=html
open htmlcov/index.html  # macOS/Linux
start htmlcov\index.html # Windows
```

## 📊 Environment Variables

```bash
# Create .env file
cp .env.example .env

# Edit with your values
APP_NAME=ChatServer
APP_VERSION=1.0.0
DEBUG=false
HOST=0.0.0.0
PORT=8000
DATABASE_URL=postgresql+asyncpg://user:pass@localhost/chatdb
LOG_LEVEL=INFO
```

## 🚀 Deployment Quick Steps

### Heroku
```bash
heroku login
heroku create your-app
git push heroku main
```

### AWS ECS
```bash
aws ecs register-task-definition --cli-input-json file://task.json
aws ecs create-service --cluster prod --service-name chat-server --task-definition chat-server:1
```

### Kubernetes
```bash
kubectl apply -f k8s/deployment.yaml
```

See [DEPLOYMENT.md](DEPLOYMENT.md) for detailed instructions.

## 🆘 Troubleshooting

| Problem | Solution |
|---------|----------|
| `ModuleNotFoundError` | Run `pip install -r requirements.txt` |
| `Database connection error` | Check DATABASE_URL in .env |
| `Port 8000 in use` | Change PORT in .env or kill process |
| `Docker build fails` | Run `docker system prune` and rebuild |
| `Tests fail` | Run `pytest -v` to see details |
| `Import errors` | Run `pip install -r requirements.txt` |

## 📞 Key Contacts & Resources

- **Issues**: Check GitHub Issues page
- **Documentation**: See README.md, CONTRIBUTING.md
- **Testing**: See TESTING.md
- **Deployment**: See DEPLOYMENT.md
- **API Docs**: http://localhost:8000/docs (when running)

## ✅ Pre-Push Checklist

```bash
# Validate project structure
./validate_project.sh  # or validate_project.bat on Windows

# Run all quality checks
black src/ tests/
ruff check src/ tests/
mypy src/chat_server

# Run tests
pytest --cov=src/chat_server tests/

# Test Docker
docker-compose up -d
docker-compose down

# View status
git status
git log --oneline | head -5
```

## 🎯 Version Info

- **Current Version**: 1.0.0
- **Python**: 3.11+
- **FastAPI**: 0.104.1
- **Database**: PostgreSQL 16 (SQLite for dev)
- **Status**: Production Ready ✅

## 📈 Performance Tips

1. Use connection pooling (already configured)
2. Limit message history to 50 messages
3. Enable database indexing (on username, room_name)
4. Use async/await for all I/O
5. Cache room data in memory

## 🔐 Security Reminders

- ✅ Never commit `.env` files
- ✅ Use strong database passwords
- ✅ Enable HTTPS in production
- ✅ Validate all user input
- ✅ Keep dependencies updated
- ✅ Use secrets manager for sensitive data

---

**Quick Help**: See specific docs for details
- Architecture → README.md
- Development → CONTRIBUTING.md
- Testing → TESTING.md
- Deployment → DEPLOYMENT.md
- Versions → CHANGELOG.md
