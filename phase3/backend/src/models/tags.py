"""
Tag model for Todo Intelligence Platform.

Implements tagging functionality for tasks.
"""

from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List
from datetime import datetime


# Association table for many-to-many relationship between Task and Tag
class TaskTagLink(SQLModel, table=True):
    """
    Association table for the many-to-many relationship between Task and Tag.
    """
    task_id: Optional[int] = Field(default=None, foreign_key="tasks.id", primary_key=True)
    tag_id: Optional[int] = Field(default=None, foreign_key="tags.id", primary_key=True)


class Tag(SQLModel, table=True):
    """
    Tag model for categorizing tasks.
    """
    __tablename__ = "tags"

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(nullable=False, max_length=50, unique=True, index=True)
    user_id: str = Field(
        nullable=False,
        max_length=255,
        index=True,
        description="Owner of the tag (enforces multi-user isolation)"
    )
    color: Optional[str] = Field(default="#007bff", max_length=7)  # Hex color code
    created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)
    updated_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)

    # Relationship to tasks through association table
    tasks: List["Task"] = Relationship(back_populates="tags", link_model=TaskTagLink)

    class Config:
        """SQLModel configuration."""
        json_schema_extra = {
            "example": {
                "id": 1,
                "name": "work",
                "user_id": "user_123abc",
                "color": "#ff0000",
                "created_at": "2025-12-27T10:30:00Z",
                "updated_at": "2025-12-27T10:30:00Z"
            }
        }


__all__ = ["Tag", "TaskTagLink"]