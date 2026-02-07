"""
Task CRUD API endpoints for Todo Intelligence Platform.
Provides REST API for task management alongside the AI chat interface.
"""

from fastapi import APIRouter, Depends, HTTPException, status, Path as PathParam
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete, update
from sqlalchemy.orm import selectinload
from typing import List
from datetime import datetime
import json
import logging
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)

from ..db.connection import get_db
from ..models.task import Task, TaskStatus, TaskPriority
from ..models.tags import Tag
from ..services.recurring_tasks_service import recurring_tasks_service
from ..services.reminders_service import reminders_service
from ..services.kafka_service import (
    publish_task_event,
    publish_reminder_event,
    publish_task_update_event,
    kafka_service
)

router = APIRouter()


# Request/Response Models
class TaskCreate(BaseModel):
    """Request model for creating a task."""
    title: str = Field(..., min_length=1, max_length=200, description="Task title")
    description: str | None = Field(default=None, max_length=2000, description="Optional description")
    due_date: str | None = Field(default=None, description="Due date (ISO format)")
    due_time: str | None = Field(default=None, description="Due time (HH:MM format)")
    priority: str = Field(default="medium", description="Priority level: low, medium, high")
    recurrence_pattern: dict | None = Field(default=None, description="Recurrence pattern for recurring tasks")


class TaskUpdate(BaseModel):
    """Request model for updating a task."""
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=2000)
    due_date: str | None = Field(default=None)
    due_time: str | None = Field(default=None)
    priority: str | None = Field(default=None)
    status: str | None = Field(default=None)
    recurrence_pattern: dict | None = Field(default=None, description="Recurrence pattern for recurring tasks")


class TaskResponse(BaseModel):
    """Response model for a task."""
    id: int
    user_id: str
    title: str
    description: str | None
    status: str
    priority: str
    due_date: str | None = None
    due_time: str | None = None
    completed_at: datetime | None = None
    recurrence_pattern: dict | None = None
    parent_task_id: int | None = None
    tags: list[dict] | None = []  # Include tags in response
    created_at: datetime
    updated_at: datetime

    @classmethod
    def from_orm(cls, obj):
        """Convert from ORM object to Pydantic model."""
        # Convert recurrence_pattern from JSON string to dict if it exists
        recurrence_pattern_dict = None
        if obj.recurrence_pattern:
            try:
                recurrence_pattern_dict = json.loads(obj.recurrence_pattern)
            except (TypeError, ValueError):
                recurrence_pattern_dict = obj.recurrence_pattern

        # Convert tags to dictionary format
        tags_list = []
        if hasattr(obj, 'tags') and obj.tags:
            for tag in obj.tags:
                tags_list.append({
                    "id": tag.id,
                    "name": tag.name,
                    "color": tag.color
                })

        return cls(
            id=obj.id,
            user_id=obj.user_id,
            title=obj.title,
            description=obj.description,
            status=obj.status.value if hasattr(obj.status, 'value') else obj.status,
            priority=obj.priority.value if hasattr(obj.priority, 'value') else obj.priority,
            due_date=obj.due_date.isoformat() if obj.due_date else None,
            due_time=obj.due_time.strftime('%H:%M') if obj.due_time else None,
            completed_at=obj.completed_at,
            recurrence_pattern=recurrence_pattern_dict,
            parent_task_id=obj.parent_task_id,
            tags=tags_list,
            created_at=obj.created_at,
            updated_at=obj.updated_at
        )

    class Config:
        from_attributes = True


# GET /api/{user_id}/tasks - List all tasks for user
@router.get("/{user_id}/tasks", response_model=List[TaskResponse])
async def get_tasks(
    user_id: str = PathParam(..., description="User ID"),
    db: AsyncSession = Depends(get_db),
    status_filter: str | None = None,
    priority_filter: str | None = None,
    tag_filter: str | None = None,
    search: str | None = None,
    sort: str | None = "created_at_desc"
):
    """
    Get all tasks for a user.

    Args:
        user_id: User ID
        status_filter: Optional filter by status (pending, in_progress, completed)
        priority_filter: Optional filter by priority (low, medium, high)
        tag_filter: Optional filter by tag name
        search: Optional search term for title/description
        sort: Sort order (created_at_desc, created_at_asc, due_date_asc, due_date_desc, priority_asc, priority_desc)

    Returns:
        List of tasks
    """
    try:
        # Build query with joins for tags if filtering by tag
        query = select(Task).options(selectinload(Task.tags))

        if tag_filter:
            # Join with tags to filter by tag name
            query = query.join(Task.tags).where(
                Task.user_id == user_id,
                Tag.name == tag_filter
            )
        else:
            query = query.where(Task.user_id == user_id)

        # Apply status filter if provided
        if status_filter:
            query = query.where(Task.status == status_filter)

        # Apply priority filter if provided
        if priority_filter:
            query = query.where(Task.priority == priority_filter)

        # Apply search filter if provided
        if search:
            search_pattern = f"%{search}%"
            query = query.where(
                Task.title.ilike(search_pattern) |
                Task.description.ilike(search_pattern)
            )

        # Apply sorting
        if sort == "created_at_asc":
            query = query.order_by(Task.created_at.asc())
        elif sort == "created_at_desc":
            query = query.order_by(Task.created_at.desc())
        elif sort == "due_date_asc":
            query = query.order_by(Task.due_date.asc().nulls_last())
        elif sort == "due_date_desc":
            query = query.order_by(Task.due_date.desc().nulls_last())
        elif sort == "priority_asc":
            query = query.order_by(Task.priority.asc())
        elif sort == "priority_desc":
            query = query.order_by(Task.priority.desc())
        else:
            # Default sort
            query = query.order_by(Task.created_at.desc())

        result = await db.execute(query)
        tasks = result.scalars().all()

        # Convert to response models
        return [TaskResponse.from_orm(task) for task in tasks]
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch tasks: {str(e)}"
        )


# GET /api/{user_id}/tasks/{task_id} - Get specific task
@router.get("/{user_id}/tasks/{task_id}", response_model=TaskResponse)
async def get_task(
    user_id: str = PathParam(..., description="User ID"),
    task_id: int = PathParam(..., description="Task ID"),
    db: AsyncSession = Depends(get_db)
):
    """Get a specific task by ID."""
    try:
        # Need to join with tags to load the relationship
        query = select(Task).options(selectinload(Task.tags)).where(
            Task.id == task_id,
            Task.user_id == user_id
        )
        result = await db.execute(query)
        task = result.scalar_one_or_none()

        if not task:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Task not found"
            )

        return TaskResponse.from_orm(task)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch task: {str(e)}"
        )


# POST /api/{user_id}/tasks - Create new task
@router.post("/{user_id}/tasks", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
async def create_task(
    user_id: str = PathParam(..., description="User ID"),
    task_data: TaskCreate = ...,
    db: AsyncSession = Depends(get_db)
):
    """Create a new task."""
    try:
        # Parse priority
        try:
            priority = TaskPriority(task_data.priority.lower())
        except ValueError:
            priority = TaskPriority.MEDIUM

        # Convert recurrence pattern to JSON string if provided
        recurrence_pattern_str = None
        if task_data.recurrence_pattern:
            recurrence_pattern_str = json.dumps(task_data.recurrence_pattern)

        # Create task
        task = Task(
            user_id=user_id,
            title=task_data.title,
            description=task_data.description,
            priority=priority,
            status=TaskStatus.PENDING,
            due_date=task_data.due_date,
            due_time=task_data.due_time,
            recurrence_pattern=recurrence_pattern_str,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )

        db.add(task)
        await db.commit()
        await db.refresh(task)

        # Need to reload the task with tags to return proper response
        query = select(Task).options(selectinload(Task.tags)).where(
            Task.id == task.id,
            Task.user_id == user_id
        )
        result = await db.execute(query)
        task_with_tags = result.scalar_one_or_none()

        # Schedule reminder if task has a due date
        if task.due_date:
            await reminders_service.schedule_reminders_for_task(task)

        # Publish task created event to Kafka
        try:
            await publish_task_event("created", TaskResponse.from_orm(task_with_tags).dict(), user_id)
        except Exception as e:
            logger.error(f"Failed to publish task created event: {e}")

        return TaskResponse.from_orm(task_with_tags)
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create task: {str(e)}"
        )


# PUT /api/{user_id}/tasks/{task_id} - Update task
@router.put("/{user_id}/tasks/{task_id}", response_model=TaskResponse)
async def update_task(
    user_id: str = PathParam(..., description="User ID"),
    task_id: int = PathParam(..., description="Task ID"),
    task_data: TaskUpdate = ...,
    db: AsyncSession = Depends(get_db)
):
    """Update a task."""
    try:
        # Find task with tags loaded
        query = select(Task).options(selectinload(Task.tags)).where(
            Task.id == task_id,
            Task.user_id == user_id
        )
        result = await db.execute(query)
        task = result.scalar_one_or_none()

        if not task:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Task not found"
            )

        # Update fields if provided
        if task_data.title is not None:
            task.title = task_data.title
        if task_data.description is not None:
            task.description = task_data.description
        if task_data.due_date is not None:
            task.due_date = task_data.due_date
        if task_data.due_time is not None:
            task.due_time = task_data.due_time
        if task_data.priority is not None:
            try:
                task.priority = TaskPriority(task_data.priority.lower())
            except ValueError:
                pass
        if task_data.status is not None:
            try:
                new_status = TaskStatus(task_data.status.lower())
                task.status = new_status

                # Set completed_at if marking as completed
                if new_status == TaskStatus.COMPLETED and task.completed_at is None:
                    task.completed_at = datetime.utcnow()
                elif new_status != TaskStatus.COMPLETED:
                    task.completed_at = None
            except ValueError:
                pass
        if task_data.recurrence_pattern is not None:
            task.recurrence_pattern = json.dumps(task_data.recurrence_pattern)

        task.updated_at = datetime.utcnow()

        await db.commit()
        await db.refresh(task)

        # Publish task updated event to Kafka
        try:
            await publish_task_event("updated", TaskResponse.from_orm(task).dict(), user_id)
        except Exception as e:
            logger.error(f"Failed to publish task updated event: {e}")

        return TaskResponse.from_orm(task)
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update task: {str(e)}"
        )


# PATCH /api/{user_id}/tasks/{task_id}/complete - Toggle completion
@router.patch("/{user_id}/tasks/{task_id}/complete", response_model=TaskResponse)
async def toggle_complete(
    user_id: str = PathParam(..., description="User ID"),
    task_id: int = PathParam(..., description="Task ID"),
    db: AsyncSession = Depends(get_db)
):
    """Toggle task completion status."""
    try:
        # Find task with tags loaded
        query = select(Task).options(selectinload(Task.tags)).where(
            Task.id == task_id,
            Task.user_id == user_id
        )
        result = await db.execute(query)
        task = result.scalar_one_or_none()

        if not task:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Task not found"
            )

        # Toggle status
        if task.status == TaskStatus.COMPLETED:
            task.status = TaskStatus.PENDING
            task.completed_at = None
        else:
            task.status = TaskStatus.COMPLETED
            task.completed_at = datetime.utcnow()

            # If this is a recurring task, create the next occurrence
            if task.recurrence_pattern:
                await recurring_tasks_service.create_next_occurrence(db, task)

        task.updated_at = datetime.utcnow()

        await db.commit()
        await db.refresh(task)

        # Publish task completed event to Kafka
        try:
            event_type = "completed" if task.status == TaskStatus.COMPLETED else "incomplete"
            await publish_task_event(event_type, TaskResponse.from_orm(task).dict(), user_id)
        except Exception as e:
            logger.error(f"Failed to publish task completion event: {e}")

        return TaskResponse.from_orm(task)
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to toggle task: {str(e)}"
        )


# DELETE /api/{user_id}/tasks/{task_id} - Delete task
@router.delete("/{user_id}/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(
    user_id: str = PathParam(..., description="User ID"),
    task_id: int = PathParam(..., description="Task ID"),
    db: AsyncSession = Depends(get_db)
):
    """Delete a task permanently."""
    try:
        # Verify task exists and belongs to user
        query = select(Task).where(
            Task.id == task_id,
            Task.user_id == user_id
        )
        result = await db.execute(query)
        task = result.scalar_one_or_none()

        if not task:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Task not found"
            )

        # Get task data before deletion for the event
        task_data = TaskResponse.from_orm(task).dict()

        # Delete task
        await db.delete(task)
        await db.commit()

        # Publish task deleted event to Kafka
        try:
            await publish_task_event("deleted", task_data, user_id)
        except Exception as e:
            logger.error(f"Failed to publish task deleted event: {e}")

        return None
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete task: {str(e)}"
        )
