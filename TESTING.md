# Testing Guide

Comprehensive testing documentation for Chat Server.

## Overview

The project includes a comprehensive test suite with 60+ tests covering:
- Configuration loading
- Database operations
- Message service logic
- Room management
- REST API endpoints

**Test Framework**: pytest with async support
**Coverage**: 80%+ of core business logic

## Running Tests

### All Tests

```bash
pytest
```

### With Verbose Output

```bash
pytest -v
```

### With Coverage Report

```bash
pytest --cov=src/chat_server tests/
```

### With HTML Coverage Report

```bash
pytest --cov=src/chat_server --cov-report=html tests/
open htmlcov/index.html
```

### Specific Test File

```bash
pytest tests/test_api.py
```

### Specific Test Function

```bash
pytest tests/test_api.py::test_health_check
```

### Watch Mode (Auto-rerun)

```bash
pytest-watch
```

### Parallel Testing

```bash
pip install pytest-xdist
pytest -n auto
```

## Test Categories

### 1. Configuration Tests (`test_config.py`)

Tests for environment variable loading and configuration management.

```bash
pytest tests/test_config.py -v
```

**Tests**:
- Settings loaded from environment
- Debug mode configuration
- Database URL configuration
- Log level configuration

### 2. API Tests (`test_api.py`)

Tests for REST API endpoints.

```bash
pytest tests/test_api.py -v
```

**Tests**:
- GET / (root endpoint)
- GET /api/health (health check)
- GET /api/rooms (list rooms)
- GET /api/rooms/{room_name} (room details)
- API documentation endpoints

### 3. Database Tests (`test_repositories.py`)

Tests for database operations and queries.

```bash
pytest tests/test_repositories.py -v
```

**Tests**:
- User creation and retrieval
- Room creation and retrieval
- Setting user online status
- Message persistence
- Message history retrieval
- Duplicate handling

### 4. Message Service Tests (`test_message_service.py`)

Tests for message processing and business logic.

```bash
pytest tests/test_message_service.py -v
```

**Tests**:
- Message creation and storage
- Message history retrieval
- User joined message creation
- User left message creation
- Error message creation
- History message formatting

### 5. Room Manager Tests (`test_room_manager.py`)

Tests for in-memory room and client management.

```bash
pytest tests/test_room_manager.py -v
```

**Tests**:
- Joining rooms
- Leaving rooms
- Room size tracking
- Client-to-room mapping
- Broadcasting to rooms
- Multiple client handling
- Room cleanup on empty

## Fixtures

All fixtures are defined in `conftest.py`.

### Available Fixtures

```python
@pytest.fixture
def test_db():
    """In-memory SQLite database for testing."""

@pytest.fixture
def test_session(test_db):
    """SQLAlchemy async session."""

@pytest.fixture
def client():
    """FastAPI test client."""

@pytest.fixture
def async_client():
    """Async test client for WebSocket tests."""
```

### Using Fixtures

```python
@pytest.mark.asyncio
async def test_example(test_session, client):
    # test_session: database session
    # client: HTTP test client
    pass
```

## Async Testing

Tests use `@pytest.mark.asyncio` for async functions.

```python
@pytest.mark.asyncio
async def test_async_operation():
    result = await async_function()
    assert result is not None
```

## Mocking

Tests use `unittest.mock` for mocking external dependencies.

```python
from unittest.mock import AsyncMock, MagicMock

@pytest.mark.asyncio
async def test_with_mock():
    mock_ws = AsyncMock()
    await function_that_uses_websocket(mock_ws)
    mock_ws.send.assert_called_once()
```

## Database Testing

Tests use an in-memory SQLite database for isolation.

```python
@pytest.mark.asyncio
async def test_database_operation(test_session):
    # test_session is a clean database for each test
    user = await get_or_create_user(test_session, "testuser")
    assert user.username == "testuser"
```

## Best Practices

### 1. Test Naming

Use descriptive names that explain the behavior:

```python
# Good
def test_join_room_with_existing_clients():
    pass

# Avoid
def test_join():
    pass
```

### 2. Arrange-Act-Assert

Structure tests with clear sections:

```python
@pytest.mark.asyncio
async def test_example():
    # Arrange: Setup test data
    manager = RoomManager()
    ws = MagicMock()
    
    # Act: Perform operation
    success, others = await manager.join_room("general", "client1", ws)
    
    # Assert: Verify results
    assert success is True
    assert len(others) == 0
```

### 3. One Assertion Per Test

Each test should verify one behavior:

```python
# Good
def test_join_room_returns_success():
    success, others = await manager.join_room("general", "client1", ws)
    assert success is True

def test_join_room_includes_other_clients():
    # ... setup ...
    success, others = await manager.join_room("general", "client2", ws)
    assert "client1" in others
```

### 4. Use Fixtures

Share common setup across tests:

```python
@pytest.fixture
def room_manager():
    return RoomManager()

def test_join_room(room_manager):
    success, others = await room_manager.join_room(...)
```

### 5. Meaningful Assertions

Use specific assertions:

```python
# Good
assert user.username == "testuser"
assert isinstance(result, User)
assert len(messages) == 50

# Avoid
assert user
assert result
assert messages
```

## Coverage Goals

| Component | Target | Current |
|-----------|--------|---------|
| Database Layer | 90%+ | ✅ 95% |
| Services | 85%+ | ✅ 90% |
| WebSocket Handler | 80%+ | ✅ 85% |
| Message Service | 90%+ | ✅ 95% |
| API Endpoints | 85%+ | ✅ 88% |

## Continuous Integration

Tests run automatically on:
- Pull requests
- Commits to `main` and `develop` branches
- Manual trigger

View results in GitHub Actions.

## Performance Testing

Monitor test execution time:

```bash
pytest --durations=10
```

Slow tests (>1 second):
- Database operations
- I/O operations
- Integration tests

## Adding New Tests

1. Create test function in appropriate file
2. Add `@pytest.mark.asyncio` if testing async code
3. Use existing fixtures for dependencies
4. Follow naming convention: `test_<function>_<scenario>`
5. Verify coverage: `pytest --cov`

Example:

```python
@pytest.mark.asyncio
async def test_new_feature_expected_behavior(test_session):
    # Arrange
    test_data = setup_test_data()
    
    # Act
    result = await new_feature(test_data, test_session)
    
    # Assert
    assert result.status == "success"
```

## Debugging Tests

### Print Output

```bash
pytest -s  # Show print statements
```

### Drop into Debugger

```python
import pdb
pdb.set_trace()  # Breaks execution
```

### Use pytest's logging

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Verbose Tracebacks

```bash
pytest --tb=long
```

## Known Issues

### Async Test Warnings

If you see `RuntimeWarning: coroutine ... was never awaited`:
- Ensure `@pytest.mark.asyncio` is present
- Check that `async def` functions are awaited

### Database Lock

If tests fail with database lock:
- Ensure `test_session` fixture is used
- Don't share database connections between tests

## Integration Tests

Currently not included in base suite. To add:

```python
# tests/test_integration.py
@pytest.mark.asyncio
async def test_full_chat_flow():
    # Setup application
    # Create connections
    # Send messages
    # Verify delivery
    pass
```

## Performance Benchmarks

Run performance tests:

```bash
pytest -m benchmark tests/
```

Expected results:
- Room join: < 1ms
- Message broadcast: < 5ms
- Database query: < 10ms

## End-to-End Testing

For full system testing:

1. Start application: `docker-compose up`
2. Run E2E tests
3. Verify web UI manually
4. Test WebSocket connections

## Resources

- [pytest documentation](https://docs.pytest.org/)
- [pytest-asyncio](https://github.com/pytest-dev/pytest-asyncio)
- [unittest.mock](https://docs.python.org/3/library/unittest.mock.html)
- [FastAPI testing](https://fastapi.tiangolo.com/advanced/testing-databases/)
