# Database Schema Agent - Detailed Specification

## Overview
The Database Schema Agent designs and manages database models, relationships, and migrations using SQLModel and Alembic.

---

## Core Skills

### 1. sqlmodel_generator
**Purpose**: Create SQLModel models from database specifications

**Inputs**:
- Table specifications (Task, Conversation, Message)
- Field types and constraints
- Relationship definitions

**Process**:
1. Parse table specifications
2. Generate SQLModel classes
3. Add field validators
4. Define relationships
5. Add indexes for performance

**Generated Models**:
```python
# backend/database/models.py
from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List
from datetime import datetime

class Task(SQLModel, table=True):
    """Task model for storing user todos."""

    __tablename__ = "tasks"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: str = Field(index=True, nullable=False, max_length=255)
    title: str = Field(nullable=False, max_length=500)
    description: Optional[str] = Field(default=None, max_length=2000)
    completed: bool = Field(default=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        json_schema_extra = {
            "example": {
                "user_id": "user123",
                "title": "Buy groceries",
                "description": "Milk, eggs, bread",
                "completed": False
            }
        }


class Conversation(SQLModel, table=True):
    """Conversation model for chat sessions."""

    __tablename__ = "conversations"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: str = Field(index=True, nullable=False, max_length=255)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationship to messages
    messages: List["Message"] = Relationship(
        back_populates="conversation",
        sa_relationship_kwargs={"cascade": "all, delete-orphan"}
    )

    class Config:
        json_schema_extra = {
            "example": {
                "user_id": "user123"
            }
        }


class Message(SQLModel, table=True):
    """Message model for chat history."""

    __tablename__ = "messages"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: str = Field(index=True, nullable=False, max_length=255)
    conversation_id: int = Field(foreign_key="conversations.id")
    role: str = Field(nullable=False, max_length=50)  # "user" or "assistant"
    content: str = Field(nullable=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationship to conversation
    conversation: Optional[Conversation] = Relationship(
        back_populates="messages"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "user_id": "user123",
                "conversation_id": 1,
                "role": "user",
                "content": "Add buy groceries to my list"
            }
        }
```

---

### 2. migration_builder
**Purpose**: Generate Alembic migration scripts for database schema

**Inputs**:
- SQLModel models
- Migration description
- Schema changes (if updating existing models)

**Process**:
1. Initialize Alembic if needed
2. Generate migration script
3. Add upgrade and downgrade functions
4. Include indexes and constraints
5. Validate migration

**Generated Migration**:
```python
# alembic/versions/001_initial_schema.py
"""Initial schema

Revision ID: 001
Revises:
Create Date: 2025-01-15 10:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers
revision = '001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create tasks table
    op.create_table(
        'tasks',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.String(length=255), nullable=False),
        sa.Column('title', sa.String(length=500), nullable=False),
        sa.Column('description', sa.String(length=2000), nullable=True),
        sa.Column('completed', sa.Boolean(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_tasks_user_id'), 'tasks', ['user_id'])

    # Create conversations table
    op.create_table(
        'conversations',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.String(length=255), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_conversations_user_id'), 'conversations', ['user_id'])

    # Create messages table
    op.create_table(
        'messages',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.String(length=255), nullable=False),
        sa.Column('conversation_id', sa.Integer(), nullable=False),
        sa.Column('role', sa.String(length=50), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['conversation_id'], ['conversations.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_messages_user_id'), 'messages', ['user_id'])
    op.create_index(op.f('ix_messages_conversation_id'), 'messages', ['conversation_id'])


def downgrade() -> None:
    op.drop_index(op.f('ix_messages_conversation_id'), table_name='messages')
    op.drop_index(op.f('ix_messages_user_id'), table_name='messages')
    op.drop_table('messages')

    op.drop_index(op.f('ix_conversations_user_id'), table_name='conversations')
    op.drop_table('conversations')

    op.drop_index(op.f('ix_tasks_user_id'), table_name='tasks')
    op.drop_table('tasks')
```

---

### 3. relationship_mapper
**Purpose**: Define and manage database relationships

**Inputs**:
- Model definitions
- Relationship requirements

**Process**:
1. Identify foreign key relationships
2. Set up bidirectional relationships
3. Configure cascade operations
4. Add lazy loading options
5. Validate relationship integrity

**Relationship Configuration**:
```python
# backend/database/relationships.py
from sqlmodel import Relationship
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .models import Conversation, Message

# Conversation -> Messages (one-to-many)
# Configured in models.py with cascade delete
# When conversation is deleted, all messages are deleted

# Message -> Conversation (many-to-one)
# Each message belongs to one conversation
# Uses foreign key constraint
```

---

## Database Connection Management

```python
# backend/database/connection.py
from sqlmodel import SQLModel, create_engine, Session
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from contextlib import asynccontextmanager
from typing import AsyncGenerator
import os

# Database URL from environment
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./todo.db")

# Create async engine
engine: AsyncEngine = create_async_engine(
    DATABASE_URL,
    echo=True,  # Log SQL queries
    future=True
)

# Session factory
async_session = sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False
)

@asynccontextmanager
async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """Get database session with automatic cleanup."""
    async with async_session() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def create_db_and_tables():
    """Create all database tables."""
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)


async def drop_db_and_tables():
    """Drop all database tables."""
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.drop_all)
```

---

## Database Initialization

```python
# backend/database/__init__.py
from .models import Task, Conversation, Message
from .connection import (
    get_db_session,
    create_db_and_tables,
    drop_db_and_tables,
    engine
)

__all__ = [
    "Task",
    "Conversation",
    "Message",
    "get_db_session",
    "create_db_and_tables",
    "drop_db_and_tables",
    "engine"
]
```

---

## Alembic Configuration

```python
# alembic/env.py
from logging.config import fileConfig
from sqlalchemy import engine_from_config, pool
from alembic import context
import os
import sys

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

# Import models
from backend.database.models import SQLModel
from backend.database.connection import DATABASE_URL

# Alembic Config object
config = context.config

# Set sqlalchemy.url from environment
config.set_main_option("sqlalchemy.url", DATABASE_URL)

# Interpret the config file for Python logging
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Target metadata for autogenerate
target_metadata = SQLModel.metadata


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode."""
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode."""
    connectable = engine_from_config(
        config.get_section(config.config_ini_section),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
```

```ini
# alembic.ini
[alembic]
script_location = alembic
prepend_sys_path = .
sqlalchemy.url = sqlite:///./todo.db

[loggers]
keys = root,sqlalchemy,alembic

[handlers]
keys = console

[formatters]
keys = generic

[logger_root]
level = WARN
handlers = console

[logger_sqlalchemy]
level = WARN
handlers =
qualname = sqlalchemy.engine

[logger_alembic]
level = INFO
handlers =
qualname = alembic

[handler_console]
class = StreamHandler
args = (sys.stderr,)
level = NOTSET
formatter = generic

[formatter_generic]
format = %(levelname)-5.5s [%(name)s] %(message)s
```

---

## Database Seeding (for Development)

```python
# backend/database/seed.py
from .models import Task, Conversation, Message
from .connection import get_db_session
from datetime import datetime

async def seed_database():
    """Seed database with sample data for development."""
    async with get_db_session() as session:
        # Create sample tasks
        tasks = [
            Task(
                user_id="demo_user",
                title="Buy groceries",
                description="Milk, eggs, bread",
                completed=False,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow()
            ),
            Task(
                user_id="demo_user",
                title="Call mom",
                description="Wish her happy birthday",
                completed=False,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow()
            ),
            Task(
                user_id="demo_user",
                title="Finish report",
                description="Q4 sales report",
                completed=True,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow()
            )
        ]

        for task in tasks:
            session.add(task)

        # Create sample conversation
        conversation = Conversation(
            user_id="demo_user",
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        session.add(conversation)
        await session.commit()
        await session.refresh(conversation)

        # Create sample messages
        messages = [
            Message(
                user_id="demo_user",
                conversation_id=conversation.id,
                role="user",
                content="Add buy groceries to my list",
                created_at=datetime.utcnow()
            ),
            Message(
                user_id="demo_user",
                conversation_id=conversation.id,
                role="assistant",
                content="I've added 'Buy groceries' to your task list.",
                created_at=datetime.utcnow()
            )
        ]

        for message in messages:
            session.add(message)

        await session.commit()

        print("Database seeded successfully!")
```

---

## Query Utilities

```python
# backend/database/queries.py
from sqlmodel import select
from .models import Task, Conversation, Message
from .connection import get_db_session
from typing import List, Optional

class TaskQueries:
    """Reusable task queries."""

    @staticmethod
    async def get_user_tasks(
        user_id: str,
        completed: Optional[bool] = None
    ) -> List[Task]:
        """Get all tasks for a user, optionally filtered by completion status."""
        async with get_db_session() as session:
            query = select(Task).where(Task.user_id == user_id)

            if completed is not None:
                query = query.where(Task.completed == completed)

            query = query.order_by(Task.created_at.desc())

            result = await session.execute(query)
            return result.scalars().all()

    @staticmethod
    async def get_task_by_id(user_id: str, task_id: int) -> Optional[Task]:
        """Get a specific task by ID for a user."""
        async with get_db_session() as session:
            query = select(Task).where(
                Task.id == task_id,
                Task.user_id == user_id
            )
            result = await session.execute(query)
            return result.scalar_one_or_none()


class ConversationQueries:
    """Reusable conversation queries."""

    @staticmethod
    async def get_conversation_with_messages(
        conversation_id: int,
        user_id: str
    ) -> Optional[Conversation]:
        """Get conversation with all messages."""
        async with get_db_session() as session:
            query = select(Conversation).where(
                Conversation.id == conversation_id,
                Conversation.user_id == user_id
            )
            result = await session.execute(query)
            conversation = result.scalar_one_or_none()

            if conversation:
                # Load messages
                msg_query = select(Message).where(
                    Message.conversation_id == conversation_id
                ).order_by(Message.created_at.asc())

                msg_result = await session.execute(msg_query)
                conversation.messages = msg_result.scalars().all()

            return conversation

    @staticmethod
    async def create_conversation(user_id: str) -> Conversation:
        """Create a new conversation."""
        async with get_db_session() as session:
            conversation = Conversation(
                user_id=user_id,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow()
            )
            session.add(conversation)
            await session.commit()
            await session.refresh(conversation)
            return conversation
```

---

## Testing Database Operations

```python
# tests/test_database.py
import pytest
from backend.database import Task, Conversation, Message
from backend.database.connection import (
    get_db_session,
    create_db_and_tables,
    drop_db_and_tables
)

@pytest.fixture(scope="function")
async def setup_database():
    """Setup test database."""
    await create_db_and_tables()
    yield
    await drop_db_and_tables()

@pytest.mark.asyncio
async def test_create_task(setup_database):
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
        assert task.title == "Test task"

@pytest.mark.asyncio
async def test_create_conversation_with_messages(setup_database):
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

        assert conversation.id is not None
        assert message.conversation_id == conversation.id
```

---

## Project Structure

```
backend/
├── database/
│   ├── __init__.py
│   ├── models.py              # SQLModel models
│   ├── connection.py          # Database connection
│   ├── queries.py             # Reusable queries
│   ├── relationships.py       # Relationship docs
│   └── seed.py                # Seed data for dev
├── alembic/
│   ├── versions/
│   │   └── 001_initial_schema.py
│   ├── env.py
│   └── README
└── alembic.ini

tests/
└── test_database.py
```

---

## Migration Commands

```bash
# Initialize Alembic (first time only)
alembic init alembic

# Create a new migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head

# Rollback one migration
alembic downgrade -1

# Show current version
alembic current

# Show migration history
alembic history
```

---

## Success Criteria

- All three models (Task, Conversation, Message) are defined correctly
- Relationships between models work properly
- Migrations can be applied and rolled back
- Database sessions are properly managed
- Indexes are created for performance
- Query utilities simplify common operations
- Tests cover all database operations
- Documentation is complete
