# MCP Server Agent - Detailed Specification

## Overview
The MCP Server Agent builds and manages the Model Context Protocol server with all tool implementations for task management.

---

## Core Skills

### 1. mcp_tool_generator
**Purpose**: Generate MCP tool definitions from specifications

**Inputs**:
- Tool specification (name, parameters, description)
- Database schema models
- Expected input/output formats

**Process**:
1. Parse tool specification
2. Generate tool schema (JSON Schema format)
3. Create tool handler function
4. Add input validation
5. Implement database operations
6. Format output response

**Example Generation**:

Input Spec:
```yaml
tool: add_task
parameters:
  - user_id: string, required
  - title: string, required
  - description: string, optional
returns:
  - task_id: integer
  - status: string
  - title: string
```

Output Code:
```python
# mcp_server/tools/add_task.py
from mcp.server import Tool
from pydantic import BaseModel
from typing import Optional
from ..database import get_db_session
from ..models import Task

class AddTaskInput(BaseModel):
    user_id: str
    title: str
    description: Optional[str] = None

class AddTaskOutput(BaseModel):
    task_id: int
    status: str
    title: str

async def add_task_handler(input: AddTaskInput) -> AddTaskOutput:
    """Create a new task for the user."""
    async with get_db_session() as session:
        task = Task(
            user_id=input.user_id,
            title=input.title,
            description=input.description,
            completed=False
        )
        session.add(task)
        await session.commit()
        await session.refresh(task)

        return AddTaskOutput(
            task_id=task.id,
            status="created",
            title=task.title
        )

# Tool registration
add_task_tool = Tool(
    name="add_task",
    description="Create a new task for the user",
    input_schema=AddTaskInput.model_json_schema(),
    handler=add_task_handler
)
```

---

### 2. mcp_server_builder
**Purpose**: Create FastAPI server with MCP integration

**Inputs**:
- All tool definitions
- Database configuration
- Server configuration (port, CORS, etc.)

**Process**:
1. Create FastAPI application
2. Set up MCP server instance
3. Register all tools
4. Configure CORS for frontend
5. Add health check endpoint
6. Set up error handling
7. Configure logging

**Generated Files**:
- `mcp_server/main.py` - FastAPI application entry point
- `mcp_server/server.py` - MCP server setup
- `mcp_server/config.py` - Configuration management
- `mcp_server/middleware.py` - Error handling and logging

**Example Output**:
```python
# mcp_server/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from mcp.server.fastapi import add_mcp_to_fastapi
from .server import mcp_server
from .config import settings

app = FastAPI(
    title="Todo MCP Server",
    description="MCP server for task management",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add MCP server to FastAPI
add_mcp_to_fastapi(app, mcp_server)

@app.get("/health")
async def health_check():
    return {"status": "healthy", "version": "1.0.0"}

@app.get("/tools")
async def list_tools():
    """List all available MCP tools."""
    return {
        "tools": [
            {"name": tool.name, "description": tool.description}
            for tool in mcp_server.list_tools()
        ]
    }
```

---

### 3. tool_validator
**Purpose**: Validate tool inputs/outputs against MCP specification

**Inputs**:
- Tool input data
- Tool schema definition

**Process**:
1. Validate input against JSON Schema
2. Check required fields
3. Validate field types
4. Check value constraints
5. Return validation errors with clear messages

**Generated Validation Code**:
```python
# mcp_server/validation.py
from typing import Any, Dict, List
from pydantic import ValidationError
import jsonschema

class ToolValidationError(Exception):
    """Raised when tool input validation fails."""
    def __init__(self, errors: List[str]):
        self.errors = errors
        super().__init__(f"Validation failed: {', '.join(errors)}")

def validate_tool_input(
    tool_name: str,
    input_data: Dict[str, Any],
    schema: Dict[str, Any]
) -> None:
    """Validate tool input against schema."""
    try:
        jsonschema.validate(instance=input_data, schema=schema)
    except jsonschema.ValidationError as e:
        raise ToolValidationError([
            f"Tool '{tool_name}' input validation failed: {e.message}"
        ])

def validate_user_id(user_id: str) -> None:
    """Validate user_id format."""
    if not user_id or not isinstance(user_id, str):
        raise ToolValidationError(["user_id must be a non-empty string"])
    if len(user_id) > 255:
        raise ToolValidationError(["user_id must be less than 255 characters"])
```

---

## All MCP Tools Implementation

### Tool 1: add_task
```python
# mcp_server/tools/add_task.py
from mcp.server import Tool
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class AddTaskInput(BaseModel):
    user_id: str = Field(..., description="User identifier")
    title: str = Field(..., min_length=1, max_length=500, description="Task title")
    description: Optional[str] = Field(None, max_length=2000, description="Task description")

class AddTaskOutput(BaseModel):
    task_id: int
    status: str
    title: str

async def add_task_handler(input: AddTaskInput) -> AddTaskOutput:
    from ..database import get_db_session
    from ..models import Task

    async with get_db_session() as session:
        task = Task(
            user_id=input.user_id,
            title=input.title,
            description=input.description,
            completed=False,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        session.add(task)
        await session.commit()
        await session.refresh(task)

        return AddTaskOutput(
            task_id=task.id,
            status="created",
            title=task.title
        )

add_task_tool = Tool(
    name="add_task",
    description="Create a new task for the user",
    input_schema=AddTaskInput.model_json_schema(),
    handler=add_task_handler
)
```

### Tool 2: list_tasks
```python
# mcp_server/tools/list_tasks.py
from mcp.server import Tool
from pydantic import BaseModel, Field
from typing import List, Optional, Literal
from datetime import datetime

class ListTasksInput(BaseModel):
    user_id: str = Field(..., description="User identifier")
    status: Literal["all", "pending", "completed"] = Field(
        default="all",
        description="Filter by task status"
    )

class TaskItem(BaseModel):
    id: int
    title: str
    description: Optional[str]
    completed: bool
    created_at: datetime
    updated_at: datetime

class ListTasksOutput(BaseModel):
    tasks: List[TaskItem]
    total: int

async def list_tasks_handler(input: ListTasksInput) -> ListTasksOutput:
    from ..database import get_db_session
    from ..models import Task
    from sqlalchemy import select

    async with get_db_session() as session:
        query = select(Task).where(Task.user_id == input.user_id)

        if input.status == "pending":
            query = query.where(Task.completed == False)
        elif input.status == "completed":
            query = query.where(Task.completed == True)

        query = query.order_by(Task.created_at.desc())

        result = await session.execute(query)
        tasks = result.scalars().all()

        task_items = [
            TaskItem(
                id=task.id,
                title=task.title,
                description=task.description,
                completed=task.completed,
                created_at=task.created_at,
                updated_at=task.updated_at
            )
            for task in tasks
        ]

        return ListTasksOutput(tasks=task_items, total=len(task_items))

list_tasks_tool = Tool(
    name="list_tasks",
    description="Retrieve tasks from the list with optional status filter",
    input_schema=ListTasksInput.model_json_schema(),
    handler=list_tasks_handler
)
```

### Tool 3: complete_task
```python
# mcp_server/tools/complete_task.py
from mcp.server import Tool
from pydantic import BaseModel, Field
from datetime import datetime

class CompleteTaskInput(BaseModel):
    user_id: str = Field(..., description="User identifier")
    task_id: int = Field(..., description="Task ID to complete")

class CompleteTaskOutput(BaseModel):
    task_id: int
    status: str
    title: str

class TaskNotFoundError(Exception):
    pass

async def complete_task_handler(input: CompleteTaskInput) -> CompleteTaskOutput:
    from ..database import get_db_session
    from ..models import Task
    from sqlalchemy import select

    async with get_db_session() as session:
        query = select(Task).where(
            Task.id == input.task_id,
            Task.user_id == input.user_id
        )
        result = await session.execute(query)
        task = result.scalar_one_or_none()

        if not task:
            raise TaskNotFoundError(
                f"Task {input.task_id} not found for user {input.user_id}"
            )

        task.completed = True
        task.updated_at = datetime.utcnow()
        await session.commit()

        return CompleteTaskOutput(
            task_id=task.id,
            status="completed",
            title=task.title
        )

complete_task_tool = Tool(
    name="complete_task",
    description="Mark a task as complete",
    input_schema=CompleteTaskInput.model_json_schema(),
    handler=complete_task_handler
)
```

### Tool 4: delete_task
```python
# mcp_server/tools/delete_task.py
from mcp.server import Tool
from pydantic import BaseModel, Field

class DeleteTaskInput(BaseModel):
    user_id: str = Field(..., description="User identifier")
    task_id: int = Field(..., description="Task ID to delete")

class DeleteTaskOutput(BaseModel):
    task_id: int
    status: str
    title: str

async def delete_task_handler(input: DeleteTaskInput) -> DeleteTaskOutput:
    from ..database import get_db_session
    from ..models import Task
    from sqlalchemy import select

    async with get_db_session() as session:
        query = select(Task).where(
            Task.id == input.task_id,
            Task.user_id == input.user_id
        )
        result = await session.execute(query)
        task = result.scalar_one_or_none()

        if not task:
            raise TaskNotFoundError(
                f"Task {input.task_id} not found for user {input.user_id}"
            )

        title = task.title
        await session.delete(task)
        await session.commit()

        return DeleteTaskOutput(
            task_id=input.task_id,
            status="deleted",
            title=title
        )

delete_task_tool = Tool(
    name="delete_task",
    description="Remove a task from the list",
    input_schema=DeleteTaskInput.model_json_schema(),
    handler=delete_task_handler
)
```

### Tool 5: update_task
```python
# mcp_server/tools/update_task.py
from mcp.server import Tool
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class UpdateTaskInput(BaseModel):
    user_id: str = Field(..., description="User identifier")
    task_id: int = Field(..., description="Task ID to update")
    title: Optional[str] = Field(None, min_length=1, max_length=500)
    description: Optional[str] = Field(None, max_length=2000)

class UpdateTaskOutput(BaseModel):
    task_id: int
    status: str
    title: str

async def update_task_handler(input: UpdateTaskInput) -> UpdateTaskOutput:
    from ..database import get_db_session
    from ..models import Task
    from sqlalchemy import select

    async with get_db_session() as session:
        query = select(Task).where(
            Task.id == input.task_id,
            Task.user_id == input.user_id
        )
        result = await session.execute(query)
        task = result.scalar_one_or_none()

        if not task:
            raise TaskNotFoundError(
                f"Task {input.task_id} not found for user {input.user_id}"
            )

        if input.title is not None:
            task.title = input.title
        if input.description is not None:
            task.description = input.description

        task.updated_at = datetime.utcnow()
        await session.commit()
        await session.refresh(task)

        return UpdateTaskOutput(
            task_id=task.id,
            status="updated",
            title=task.title
        )

update_task_tool = Tool(
    name="update_task",
    description="Modify task title or description",
    input_schema=UpdateTaskInput.model_json_schema(),
    handler=update_task_handler
)
```

---

## MCP Server Setup

### Main Server File
```python
# mcp_server/server.py
from mcp.server import MCPServer
from .tools.add_task import add_task_tool
from .tools.list_tasks import list_tasks_tool
from .tools.complete_task import complete_task_tool
from .tools.delete_task import delete_task_tool
from .tools.update_task import update_task_tool

# Initialize MCP Server
mcp_server = MCPServer(
    name="todo-mcp-server",
    version="1.0.0",
    description="MCP server for task management operations"
)

# Register all tools
mcp_server.register_tool(add_task_tool)
mcp_server.register_tool(list_tasks_tool)
mcp_server.register_tool(complete_task_tool)
mcp_server.register_tool(delete_task_tool)
mcp_server.register_tool(update_task_tool)

# Error handlers
@mcp_server.error_handler(TaskNotFoundError)
def handle_task_not_found(error: TaskNotFoundError):
    return {
        "error": "task_not_found",
        "message": str(error)
    }

@mcp_server.error_handler(Exception)
def handle_generic_error(error: Exception):
    return {
        "error": "internal_error",
        "message": "An unexpected error occurred"
    }
```

---

## Testing MCP Tools

```python
# tests/test_mcp_tools.py
import pytest
from mcp_server.tools.add_task import add_task_handler, AddTaskInput
from mcp_server.tools.list_tasks import list_tasks_handler, ListTasksInput

@pytest.mark.asyncio
async def test_add_task():
    input = AddTaskInput(
        user_id="test_user",
        title="Test task",
        description="Test description"
    )

    output = await add_task_handler(input)

    assert output.status == "created"
    assert output.title == "Test task"
    assert output.task_id > 0

@pytest.mark.asyncio
async def test_list_tasks():
    input = ListTasksInput(
        user_id="test_user",
        status="all"
    )

    output = await list_tasks_handler(input)

    assert isinstance(output.tasks, list)
    assert output.total >= 0
```

---

## Project Structure

```
mcp_server/
├── __init__.py
├── main.py                 # FastAPI entry point
├── server.py               # MCP server setup
├── config.py               # Configuration
├── database.py             # Database session management
├── models.py               # SQLModel models (from Database Agent)
├── middleware.py           # Error handling, logging
├── tools/
│   ├── __init__.py
│   ├── add_task.py
│   ├── list_tasks.py
│   ├── complete_task.py
│   ├── delete_task.py
│   └── update_task.py
├── validation.py           # Input validation utilities
└── exceptions.py           # Custom exceptions

tests/
├── __init__.py
├── test_mcp_tools.py
├── test_validation.py
└── conftest.py             # Pytest fixtures
```

---

## Configuration

```python
# mcp_server/config.py
from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = "sqlite+aiosqlite:///./todo.db"

    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # CORS
    CORS_ORIGINS: List[str] = ["http://localhost:3000"]

    # Logging
    LOG_LEVEL: str = "INFO"

    class Config:
        env_file = ".env"

settings = Settings()
```

---

## Success Criteria

- All 5 MCP tools implemented correctly
- Tools are stateless and use database for state
- Proper error handling for all edge cases
- Input validation on all tools
- Tool schemas match MCP specification
- FastAPI server runs and exposes tools
- Tests pass with >80% coverage
- Documentation is complete
