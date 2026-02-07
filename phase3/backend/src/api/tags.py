"""
Tag CRUD API endpoints for Todo Intelligence Platform.
Provides REST API for tag management.
"""

from fastapi import APIRouter, Depends, HTTPException, status, Path as PathParam
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete, update
from typing import List
from datetime import datetime
from pydantic import BaseModel, Field

from ..db.connection import get_db
from ..models.tags import Tag
from ..models.task import Task

router = APIRouter()


# Request/Response Models
class TagCreate(BaseModel):
    """Request model for creating a tag."""
    name: str = Field(..., min_length=1, max_length=50, description="Tag name")
    color: str = Field(default="#007bff", max_length=7, description="Color code in hex format")


class TagUpdate(BaseModel):
    """Request model for updating a tag."""
    name: str | None = Field(default=None, min_length=1, max_length=50)
    color: str | None = Field(default=None, max_length=7)


class TagResponse(BaseModel):
    """Response model for a tag."""
    id: int
    name: str
    user_id: str
    color: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# GET /api/{user_id}/tags - List all tags for user
@router.get("/{user_id}/tags", response_model=List[TagResponse])
async def get_tags(
    user_id: str = PathParam(..., description="User ID"),
    db: AsyncSession = Depends(get_db),
    name_filter: str | None = None
):
    """
    Get all tags for a user.

    Args:
        user_id: User ID
        name_filter: Optional filter by tag name (partial match)

    Returns:
        List of tags
    """
    try:
        # Build query
        query = select(Tag).where(Tag.user_id == user_id)

        # Apply name filter if provided
        if name_filter:
            query = query.where(Tag.name.contains(name_filter))

        # Order by name
        query = query.order_by(Tag.name)

        result = await db.execute(query)
        tags = result.scalars().all()

        return tags
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch tags: {str(e)}"
        )


# GET /api/{user_id}/tags/{tag_id} - Get specific tag
@router.get("/{user_id}/tags/{tag_id}", response_model=TagResponse)
async def get_tag(
    user_id: str = PathParam(..., description="User ID"),
    tag_id: int = PathParam(..., description="Tag ID"),
    db: AsyncSession = Depends(get_db)
):
    """Get a specific tag by ID."""
    try:
        query = select(Tag).where(
            Tag.id == tag_id,
            Tag.user_id == user_id
        )
        result = await db.execute(query)
        tag = result.scalar_one_or_none()

        if not tag:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Tag not found"
            )

        return tag
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch tag: {str(e)}"
        )


# POST /api/{user_id}/tags - Create new tag
@router.post("/{user_id}/tags", response_model=TagResponse, status_code=status.HTTP_201_CREATED)
async def create_tag(
    user_id: str = PathParam(..., description="User ID"),
    tag_data: TagCreate = ...,
    db: AsyncSession = Depends(get_db)
):
    """Create a new tag."""
    try:
        # Check if tag with this name already exists for the user
        query = select(Tag).where(
            Tag.name == tag_data.name,
            Tag.user_id == user_id
        )
        result = await db.execute(query)
        existing_tag = result.scalar_one_or_none()
        
        if existing_tag:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Tag with this name already exists for this user"
            )

        # Create tag
        tag = Tag(
            name=tag_data.name,
            user_id=user_id,
            color=tag_data.color,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )

        db.add(tag)
        await db.commit()
        await db.refresh(tag)

        return tag
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create tag: {str(e)}"
        )


# PUT /api/{user_id}/tags/{tag_id} - Update tag
@router.put("/{user_id}/tags/{tag_id}", response_model=TagResponse)
async def update_tag(
    user_id: str = PathParam(..., description="User ID"),
    tag_id: int = PathParam(..., description="Tag ID"),
    tag_data: TagUpdate = ...,
    db: AsyncSession = Depends(get_db)
):
    """Update a tag."""
    try:
        # Find tag
        query = select(Tag).where(
            Tag.id == tag_id,
            Tag.user_id == user_id
        )
        result = await db.execute(query)
        tag = result.scalar_one_or_none()

        if not tag:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Tag not found"
            )

        # Update fields if provided
        if tag_data.name is not None:
            # Check if new name conflicts with another tag for this user
            conflict_query = select(Tag).where(
                Tag.name == tag_data.name,
                Tag.user_id == user_id,
                Tag.id != tag_id  # Exclude current tag from check
            )
            conflict_result = await db.execute(conflict_query)
            conflict_tag = conflict_result.scalar_one_or_none()
            
            if conflict_tag:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Tag with this name already exists for this user"
                )
            
            tag.name = tag_data.name
        if tag_data.color is not None:
            tag.color = tag_data.color

        tag.updated_at = datetime.utcnow()

        await db.commit()
        await db.refresh(tag)

        return tag
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update tag: {str(e)}"
        )


# DELETE /api/{user_id}/tags/{tag_id} - Delete tag
@router.delete("/{user_id}/tags/{tag_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_tag(
    user_id: str = PathParam(..., description="User ID"),
    tag_id: int = PathParam(..., description="Tag ID"),
    db: AsyncSession = Depends(get_db)
):
    """Delete a tag permanently."""
    try:
        # Verify tag exists and belongs to user
        query = select(Tag).where(
            Tag.id == tag_id,
            Tag.user_id == user_id
        )
        result = await db.execute(query)
        tag = result.scalar_one_or_none()

        if not tag:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Tag not found"
            )

        # Delete tag
        await db.delete(tag)
        await db.commit()

        return None
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete tag: {str(e)}"
        )


# POST /api/{user_id}/tasks/{task_id}/tags/{tag_id} - Add tag to task
@router.post("/{user_id}/tasks/{task_id}/tags/{tag_id}", status_code=status.HTTP_204_NO_CONTENT)
async def add_tag_to_task(
    user_id: str = PathParam(..., description="User ID"),
    task_id: int = PathParam(..., description="Task ID"),
    tag_id: int = PathParam(..., description="Tag ID"),
    db: AsyncSession = Depends(get_db)
):
    """Add a tag to a task."""
    try:
        # Verify task exists and belongs to user
        task_query = select(Task).where(
            Task.id == task_id,
            Task.user_id == user_id
        )
        task_result = await db.execute(task_query)
        task = task_result.scalar_one_or_none()

        if not task:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Task not found or does not belong to user"
            )

        # Verify tag exists and belongs to user
        tag_query = select(Tag).where(
            Tag.id == tag_id,
            Tag.user_id == user_id
        )
        tag_result = await db.execute(tag_query)
        tag = tag_result.scalar_one_or_none()

        if not tag:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Tag not found or does not belong to user"
            )

        # Add tag to task (using raw SQL to insert into junction table)
        # Since we don't have a direct model for the junction table, we'll use raw SQL
        await db.execute(
            "INSERT INTO task_tags (task_id, tag_id) VALUES (:task_id, :tag_id) "
            "ON CONFLICT DO NOTHING",  # Avoid duplicate entries
            {"task_id": task_id, "tag_id": tag_id}
        )
        await db.commit()

        return None
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to add tag to task: {str(e)}"
        )


# DELETE /api/{user_id}/tasks/{task_id}/tags/{tag_id} - Remove tag from task
@router.delete("/{user_id}/tasks/{task_id}/tags/{tag_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_tag_from_task(
    user_id: str = PathParam(..., description="User ID"),
    task_id: int = PathParam(..., description="Task ID"),
    tag_id: int = PathParam(..., description="Tag ID"),
    db: AsyncSession = Depends(get_db)
):
    """Remove a tag from a task."""
    try:
        # Verify task exists and belongs to user
        task_query = select(Task).where(
            Task.id == task_id,
            Task.user_id == user_id
        )
        task_result = await db.execute(task_query)
        task = task_result.scalar_one_or_none()

        if not task:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Task not found or does not belong to user"
            )

        # Verify tag exists and belongs to user
        tag_query = select(Tag).where(
            Tag.id == tag_id,
            Tag.user_id == user_id
        )
        tag_result = await db.execute(tag_query)
        tag = tag_result.scalar_one_or_none()

        if not tag:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Tag not found or does not belong to user"
            )

        # Remove tag from task (using raw SQL to delete from junction table)
        await db.execute(
            "DELETE FROM task_tags WHERE task_id = :task_id AND tag_id = :tag_id",
            {"task_id": task_id, "tag_id": tag_id}
        )
        await db.commit()

        return None
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to remove tag from task: {str(e)}"
        )