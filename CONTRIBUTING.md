# Contributing to Chat Server

Thank you for your interest in contributing to the Chat Server project!

## Development Setup

### Prerequisites
- Python 3.11+
- PostgreSQL
- Docker & Docker Compose (optional)

### Local Development Environment

1. Clone the repository:
```bash
git clone <repository-url>
cd chat-server
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies (including dev tools):
```bash
pip install -r requirements.txt
```

4. Set up environment:
```bash
cp .env.example .env
```

5. Start development with Docker Compose:
```bash
docker-compose up
```

## Code Style

### Format Code
```bash
black src/ tests/
```

### Lint Code
```bash
ruff check src/ tests/
```

### Type Checking
```bash
mypy src/chat_server
```

### Run All Quality Checks
```bash
black src/ tests/ && ruff check src/ tests/ && mypy src/chat_server
```

## Testing

### Run Tests
```bash
pytest
```

### Run Tests with Coverage
```bash
pytest --cov=src/chat_server tests/
```

### Watch Mode (Auto-rerun on file changes)
```bash
pytest-watch
```

## Commit Guidelines

1. Create a new branch:
```bash
git checkout -b feature/your-feature-name
```

2. Make your changes and commit:
```bash
git add .
git commit -m "feat: description of changes"
```

3. Push and create a Pull Request:
```bash
git push origin feature/your-feature-name
```

## Commit Message Format

Use conventional commits:
- `feat:` for new features
- `fix:` for bug fixes
- `docs:` for documentation
- `test:` for tests
- `refactor:` for code refactoring
- `chore:` for maintenance tasks

Example:
```
feat: add user authentication endpoint

- Implements JWT token generation
- Adds password hashing with bcrypt
- Includes user login validation
```

## Pull Request Process

1. Ensure all tests pass locally
2. Update documentation if needed
3. Add tests for new features
4. Ensure code follows project style
5. Update CHANGELOG.md if applicable
6. Request review from maintainers

## Project Structure

```
src/chat_server/
├── main.py              # Application entry point
├── config.py            # Configuration management
├── logger.py            # Logging setup
├── models/schemas.py    # Pydantic models
├── database/            # Database layer
├── services/            # Business logic
├── handlers/            # WebSocket handling
└── utils/               # Utilities

tests/
├── test_config.py       # Config tests
├── test_api.py          # API endpoint tests
├── test_repositories.py # Database tests
├── test_message_service.py
├── test_room_manager.py
└── conftest.py          # Pytest fixtures
```

## Adding New Features

### Adding a New API Endpoint

1. Add Pydantic model in `models/schemas.py`
2. Add repository function in `database/repositories.py` if needed
3. Add service logic in `services/`
4. Add handler in `main.py`
5. Add tests in `tests/test_api.py`

### Adding a New Service

1. Create `services/your_service.py`
2. Implement with proper async/await
3. Add unit tests
4. Export from `services/__init__.py`

## Documentation

- Update README.md for user-facing changes
- Add docstrings to all new functions
- Update API reference if adding endpoints
- Add type hints to all functions

## Performance Considerations

- Use async/await for all I/O operations
- Avoid blocking calls in handlers
- Use connection pooling for databases
- Cache frequently accessed data
- Profile before optimizing

## Security Guidelines

- Never commit `.env` files
- Validate all user input
- Use parameterized queries
- Don't log sensitive information
- Use HTTPS in production
- Keep dependencies updated

## Questions or Issues?

- Check existing GitHub issues
- Read the documentation
- Ask in pull request comments
- Create a new issue for bugs

## License

By contributing to this project, you agree your code will be licensed under the MIT License.
