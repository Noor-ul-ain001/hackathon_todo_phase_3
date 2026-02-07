# Skill: pytest_generator

## Purpose
Generate comprehensive pytest test suites for Python code with fixtures, mocks, and async support.

## Test Categories

1. **Unit Tests** - Test individual functions/methods
2. **Integration Tests** - Test component interactions
3. **API Tests** - Test HTTP endpoints
4. **Database Tests** - Test database operations
5. **Tool Tests** - Test MCP tools

## Template Structure

```python
# tests/test_{module_name}.py
"""
Tests for {module_name}.

This module tests:
- {functionality_1}
- {functionality_2}
- {functionality_3}
"""
import pytest
from unittest.mock import Mock, AsyncMock, patch

# Import code under test
from {package}.{module} import {function_or_class}


# Fixtures
@pytest.fixture
async def {fixture_name}():
    """
    Fixture description.

    Yields:
        {type}: Description
    """
    # Setup
    instance = ...
    yield instance
    # Teardown
    ...


# Tests
@pytest.mark.asyncio
async def test_{function_name}_success():
    """Test {function_name} with valid inputs."""
    # Arrange
    ...

    # Act
    result = await {function_name}(...)

    # Assert
    assert result == expected
```

## Example: Testing MCP Tools

```python
# tests/test_mcp_tools.py
"""Tests for MCP tools."""
import pytest
from datetime import datetime
from mcp_server.tools.add_task import (
    add_task_handler,
    AddTaskInput,
    AddTaskOutput
)
from backend.database import Task
from backend.database.connection import (
    get_db_session,
    create_db_and_tables,
    drop_db_and_tables
)


@pytest.fixture(scope="function")
async def clean_database():
    """Create clean database for each test."""
    await create_db_and_tables()
    yield
    await drop_db_and_tables()


@pytest.mark.asyncio
async def test_add_task_success(clean_database):
    """Test successfully adding a task."""
    # Arrange
    input_data = AddTaskInput(
        user_id="test_user",
        title="Buy groceries",
        description="Milk and eggs"
    )

    # Act
    result = await add_task_handler(input_data)

    # Assert
    assert isinstance(result, AddTaskOutput)
    assert result.status == "created"
    assert result.title == "Buy groceries"
    assert result.task_id > 0

    # Verify in database
    async with get_db_session() as session:
        query = select(Task).where(Task.id == result.task_id)
        db_result = await session.execute(query)
        task = db_result.scalar_one()

        assert task.user_id == "test_user"
        assert task.title == "Buy groceries"
        assert task.description == "Milk and eggs"
        assert task.completed == False


@pytest.mark.asyncio
async def test_add_task_without_description(clean_database):
    """Test adding task without description."""
    input_data = AddTaskInput(
        user_id="test_user",
        title="Simple task"
    )

    result = await add_task_handler(input_data)

    assert result.status == "created"
    assert result.title == "Simple task"


@pytest.mark.asyncio
async def test_add_task_validation_error():
    """Test that empty title fails validation."""
    with pytest.raises(ValidationError):
        AddTaskInput(
            user_id="test_user",
            title=""  # Empty title should fail
        )


@pytest.mark.asyncio
async def test_add_task_strips_whitespace(clean_database):
    """Test that whitespace is stripped from title."""
    input_data = AddTaskInput(
        user_id="test_user",
        title="  Spaced task  "
    )

    result = await add_task_handler(input_data)

    assert result.title == "Spaced task"  # Whitespace stripped
```

## Example: Testing API Endpoints

```python
# tests/test_api.py
"""Tests for API endpoints."""
import pytest
from httpx import AsyncClient
from fastapi import status
from backend.main import app


@pytest.fixture
async def client():
    """Async HTTP client for testing."""
    async with AsyncClient(app=app, base_url="http://test") as client:
        yield client


@pytest.mark.asyncio
async def test_chat_endpoint_success(client, clean_database):
    """Test successful chat interaction."""
    # Arrange
    payload = {
        "message": "Add buy milk to my list"
    }

    # Act
    response = await client.post(
        "/api/test_user/chat",
        json=payload
    )

    # Assert
    assert response.status_code == status.HTTP_200_OK

    data = response.json()
    assert "conversation_id" in data
    assert "response" in data
    assert "tool_calls" in data
    assert len(data["tool_calls"]) > 0
    assert data["tool_calls"][0]["tool"] == "add_task"


@pytest.mark.asyncio
async def test_chat_endpoint_with_conversation_id(client, clean_database):
    """Test chat with existing conversation."""
    # First message
    response1 = await client.post(
        "/api/test_user/chat",
        json={"message": "Add task 1"}
    )
    conversation_id = response1.json()["conversation_id"]

    # Second message in same conversation
    response2 = await client.post(
        "/api/test_user/chat",
        json={
            "message": "What tasks do I have?",
            "conversation_id": conversation_id
        }
    )

    assert response2.status_code == status.HTTP_200_OK
    data = response2.json()
    assert data["conversation_id"] == conversation_id


@pytest.mark.asyncio
async def test_chat_endpoint_invalid_user():
    """Test chat endpoint with invalid user."""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.post(
            "/api//chat",  # Empty user_id
            json={"message": "test"}
        )

        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
```

## Example: Testing Database Models

```python
# tests/test_models.py
"""Tests for database models."""
import pytest
from datetime import datetime
from backend.database.models import Task, Conversation, Message


@pytest.mark.asyncio
async def test_create_task(clean_database):
    """Test creating a task."""
    async with get_db_session() as session:
        task = Task(
            user_id="test_user",
            title="Test task",
            description="Test description",
            completed=False
        )
        session.add(task)
        await session.commit()
        await session.refresh(task)

        assert task.id is not None
        assert task.created_at is not None
        assert task.updated_at is not None


@pytest.mark.asyncio
async def test_conversation_cascade_delete(clean_database):
    """Test that deleting conversation deletes messages."""
    async with get_db_session() as session:
        # Create conversation
        conversation = Conversation(user_id="test_user")
        session.add(conversation)
        await session.commit()
        await session.refresh(conversation)

        # Add messages
        message = Message(
            user_id="test_user",
            conversation_id=conversation.id,
            role="user",
            content="Test message"
        )
        session.add(message)
        await session.commit()

        # Delete conversation
        await session.delete(conversation)
        await session.commit()

        # Verify message is deleted
        query = select(Message).where(
            Message.conversation_id == conversation.id
        )
        result = await session.execute(query)
        assert result.scalar_one_or_none() is None
```

## Fixtures for Common Scenarios

```python
# tests/conftest.py
"""Shared pytest fixtures."""
import pytest
import asyncio
from typing import AsyncGenerator
from backend.database.connection import (
    get_db_session,
    create_db_and_tables,
    drop_db_and_tables
)


@pytest.fixture(scope="session")
def event_loop():
    """Create event loop for async tests."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="function")
async def clean_database():
    """Provide clean database for each test."""
    await create_db_and_tables()
    yield
    await drop_db_and_tables()


@pytest.fixture
async def sample_tasks(clean_database):
    """Create sample tasks for testing."""
    async with get_db_session() as session:
        tasks = [
            Task(user_id="test_user", title=f"Task {i}", completed=False)
            for i in range(3)
        ]
        for task in tasks:
            session.add(task)
        await session.commit()

        return tasks


@pytest.fixture
def mock_openai_client():
    """Mock OpenAI client."""
    from unittest.mock import Mock, AsyncMock

    client = Mock()
    client.beta = Mock()
    client.beta.threads = Mock()
    client.beta.threads.create = Mock(return_value=Mock(id="thread-123"))

    return client
```

## Mocking Examples

```python
@pytest.mark.asyncio
@patch('backend.agent.conversation.OpenAI')
async def test_agent_conversation(mock_openai):
    """Test agent conversation with mocked OpenAI."""
    # Setup mock
    mock_openai.return_value.beta.threads.create.return_value = Mock(
        id="thread-123"
    )
    mock_openai.return_value.beta.threads.runs.create.return_value = Mock(
        id="run-456",
        status="completed"
    )

    # Test
    from backend.agent.conversation import ConversationManager

    manager = ConversationManager(
        openai_api_key="test-key",
        mcp_executor=Mock(),
        assistant_id="asst-789"
    )

    result = await manager.process_message(
        user_id="test_user",
        message="Add a task",
        conversation_history=[]
    )

    assert "response" in result
```

## Parametrized Tests

```python
@pytest.mark.parametrize("title,expected", [
    ("Buy milk", "Buy milk"),
    ("  Spaced  ", "Spaced"),
    ("MiXeD CaSe", "MiXeD CaSe"),
])
@pytest.mark.asyncio
async def test_add_task_title_handling(title, expected, clean_database):
    """Test various title inputs."""
    input_data = AddTaskInput(
        user_id="test_user",
        title=title
    )

    result = await add_task_handler(input_data)

    assert result.title == expected


@pytest.mark.parametrize("status,expected_count", [
    ("all", 5),
    ("pending", 3),
    ("completed", 2),
])
@pytest.mark.asyncio
async def test_list_tasks_filtering(
    status,
    expected_count,
    clean_database
):
    """Test task filtering."""
    # Create mixed tasks
    async with get_db_session() as session:
        for i in range(5):
            task = Task(
                user_id="test_user",
                title=f"Task {i}",
                completed=(i < 2)  # First 2 are completed
            )
            session.add(task)
        await session.commit()

    # Test filtering
    input_data = ListTasksInput(
        user_id="test_user",
        status=status
    )

    result = await list_tasks_handler(input_data)

    assert result.total == expected_count
```

## Coverage Configuration

```ini
# .coveragerc
[run]
source = backend,mcp_server
omit =
    */tests/*
    */migrations/*
    */__pycache__/*

[report]
precision = 2
show_missing = True
skip_covered = False

[html]
directory = htmlcov
```

## Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=backend --cov=mcp_server

# Run specific test file
pytest tests/test_mcp_tools.py

# Run specific test
pytest tests/test_mcp_tools.py::test_add_task_success

# Run with verbose output
pytest -v

# Run and stop on first failure
pytest -x

# Generate HTML coverage report
pytest --cov=backend --cov-report=html

# Run in parallel
pytest -n auto
```

## Test Organization Checklist

- [ ] One test file per module
- [ ] Clear test names describing what is tested
- [ ] Fixtures for common setup
- [ ] Mock external dependencies
- [ ] Test happy path and edge cases
- [ ] Test error handling
- [ ] Use parametrize for similar tests
- [ ] Clean database between tests
- [ ] Async tests marked with @pytest.mark.asyncio
- [ ] Coverage > 80%

## Common Pytest Patterns

```python
# Test exceptions
with pytest.raises(ValueError, match="Invalid input"):
    function_that_raises()

# Test warnings
with pytest.warns(UserWarning):
    function_that_warns()

# Skip tests
@pytest.mark.skip(reason="Not implemented yet")
def test_future_feature():
    pass

# Mark as expected to fail
@pytest.mark.xfail
def test_known_bug():
    pass

# Async fixtures
@pytest.fixture
async def async_resource():
    resource = await create_resource()
    yield resource
    await cleanup_resource(resource)
```
