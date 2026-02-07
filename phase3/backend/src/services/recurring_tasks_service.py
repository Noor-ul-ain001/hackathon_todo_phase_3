"""
Recurring Tasks Service for Todo Intelligence Platform.

Handles creation of recurring task instances based on recurrence patterns.
"""
import asyncio
import json
from datetime import datetime, date, timedelta
from typing import Dict, Any, Optional
from sqlmodel import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.task import Task, TaskStatus, TaskPriority
from ..db.connection import get_db
from ..services.kafka_service import publish_task_event
from ..api.tasks import TaskResponse


class RecurringTasksService:
    """Service to handle recurring task logic."""
    
    @staticmethod
    async def create_next_occurrence(db: AsyncSession, completed_task: Task) -> Optional[Task]:
        """
        Create the next occurrence of a recurring task based on its recurrence pattern.
        
        Args:
            db: Database session
            completed_task: The completed recurring task
            
        Returns:
            New task instance if created, None otherwise
        """
        if not completed_task.recurrence_pattern:
            return None
            
        try:
            pattern = json.loads(completed_task.recurrence_pattern)
        except (json.JSONDecodeError, TypeError):
            return None
            
        # Check if recurrence should continue
        if not RecurringTasksService._should_continue_recurrence(pattern, completed_task):
            return None
            
        # Calculate next due date based on recurrence pattern
        next_due_date = RecurringTasksService._calculate_next_date(
            completed_task.due_date, 
            pattern
        )
        
        if not next_due_date:
            return None
            
        # Create new task with same properties as original
        new_task = Task(
            user_id=completed_task.user_id,
            title=completed_task.title,
            description=completed_task.description,
            due_date=next_due_date,
            due_time=completed_task.due_time,
            priority=TaskPriority(completed_task.priority),
            status=TaskStatus.PENDING,
            recurrence_pattern=completed_task.recurrence_pattern,  # Copy recurrence pattern
            parent_task_id=completed_task.id,  # Link to the completed occurrence
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        
        # Add to database
        db.add(new_task)
        await db.commit()
        await db.refresh(new_task)

        # Publish task created event to Kafka for the new recurring task
        try:
            from ..api.tasks import TaskResponse
            await publish_task_event("created", TaskResponse.from_orm(new_task).dict(), new_task.user_id)
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Failed to publish recurring task created event: {e}")

        return new_task
    
    @staticmethod
    def _should_continue_recurrence(pattern: Dict[str, Any], task: Task) -> bool:
        """
        Determine if a recurring task should continue creating new occurrences.
        
        Args:
            pattern: Recurrence pattern
            task: The task to check
            
        Returns:
            True if recurrence should continue, False otherwise
        """
        # Check if max count reached
        if pattern.get('count'):
            # We need to count previous occurrences to compare with max count
            # This would require a query to count parent task occurrences
            # For now, we'll skip this check and rely on end_date
            pass
            
        # Check if end date reached
        if pattern.get('end_date'):
            end_date = date.fromisoformat(pattern['end_date'])
            if date.today() >= end_date:
                return False
                
        return True
    
    @staticmethod
    def _calculate_next_date(current_date: Optional[date], pattern: Dict[str, Any]) -> Optional[date]:
        """
        Calculate the next occurrence date based on the recurrence pattern.
        
        Args:
            current_date: Current occurrence date
            pattern: Recurrence pattern
            
        Returns:
            Next occurrence date or None if calculation fails
        """
        if not current_date:
            # If no current date, start from today
            current_date = date.today()
            
        frequency = pattern.get('frequency', 'daily')
        interval = pattern.get('interval', 1)
        
        if frequency == 'daily':
            next_date = current_date + timedelta(days=interval)
            # If weekdays_only is set, skip weekends
            if pattern.get('weekdays_only', False):
                while next_date.weekday() >= 5:  # Saturday=5, Sunday=6
                    next_date += timedelta(days=1)
        elif frequency == 'weekly':
            next_date = current_date + timedelta(weeks=interval)
        elif frequency == 'monthly':
            # For monthly, we add the interval to the month
            # This handles month-end edge cases appropriately
            next_month = current_date.month + interval
            next_year = current_date.year
            while next_month > 12:
                next_month -= 12
                next_year += 1
            try:
                next_date = current_date.replace(year=next_year, month=next_month)
            except ValueError:
                # Handle month-end edge cases (e.g., Jan 31 -> Feb 29/31)
                # Move to last day of the month
                if next_month in [4, 6, 9, 11]:
                    next_date = date(next_year, next_month, 30)
                elif next_month == 2:
                    if (next_year % 4 == 0 and next_year % 100 != 0) or (next_year % 400 == 0):
                        next_date = date(next_year, 2, 29)  # Leap year
                    else:
                        next_date = date(next_year, 2, 28)  # Regular February
                else:
                    next_date = date(next_year, next_month, 31)
        elif frequency == 'yearly':
            next_date = current_date.replace(year=current_date.year + interval)
        else:
            # Unknown frequency
            return None
            
        return next_date


# Global instance for use in other modules
recurring_tasks_service = RecurringTasksService()