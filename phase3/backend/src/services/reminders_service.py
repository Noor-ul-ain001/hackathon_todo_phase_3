"""
Reminders Service for Todo Intelligence Platform.

Handles scheduling and sending of reminders for tasks with due dates.
"""
import asyncio
from datetime import datetime, timedelta
from typing import Dict, Any, List
from sqlmodel import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.task import Task, TaskStatus
from ..db.connection import get_db
from ..services.kafka_service import publish_reminder_event


class RemindersService:
    """Service to handle reminder scheduling and notifications."""
    
    def __init__(self):
        self.reminder_timedelta = timedelta(hours=1)  # Default: 1 hour before due
    
    async def schedule_reminders_for_task(self, task: Task) -> bool:
        """
        Schedule a reminder for a task if it has a due date.
        
        Args:
            task: The task to schedule a reminder for
            
        Returns:
            True if reminder was scheduled, False otherwise
        """
        if not task.due_date:
            return False
            
        # Calculate when to send the reminder (e.g., 1 hour before due time)
        reminder_time = self._calculate_reminder_time(task)
        
        if not reminder_time or reminder_time <= datetime.now():
            # Either couldn't calculate reminder time or it's in the past
            return False
            
        # In a real implementation, we would schedule the reminder using:
        # 1. A job scheduler like Celery
        # 2. Dapr's job scheduler
        # 3. A background task system
        # 4. Kafka with delayed messages
        # For now, we'll publish the reminder event to Kafka

        # In the actual implementation with Dapr and Kafka:
        # 1. Publish a "schedule_reminder" event to Kafka
        # 2. Have a dedicated service listen for these events
        # 3. That service would use Dapr's job scheduler to trigger the reminder
        # 4. When triggered, it would publish a "send_reminder" event to Kafka
        # 5. Notification service would consume and send the actual notification

        try:
            # Publish reminder event to Kafka
            await publish_reminder_event(
                task_id=task.id,
                title=task.title,
                due_at=str(task.due_date) if task.due_date else "",
                remind_at=reminder_time.isoformat(),
                user_id=task.user_id
            )
            print(f"Scheduled reminder for task {task.id} at {reminder_time}")
            return True
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Failed to publish reminder event: {e}")
            return False
    
    def _calculate_reminder_time(self, task: Task) -> datetime:
        """
        Calculate when to send the reminder based on the task's due date/time.
        
        Args:
            task: The task to calculate reminder time for
            
        Returns:
            Datetime for the reminder or None if not calculable
        """
        if not task.due_date:
            return None
            
        # Start with the due date
        reminder_datetime = datetime.combine(task.due_date, datetime.min.time())
        
        # If due time is specified, use that instead of midnight
        if task.due_time:
            reminder_datetime = datetime.combine(task.due_date, task.due_time)
        
        # Subtract the reminder timedelta (e.g., 1 hour before)
        reminder_time = reminder_datetime - self.reminder_timedelta
        
        return reminder_time
    
    async def get_upcoming_reminders(self, user_id: str, db: AsyncSession, hours_ahead: int = 24) -> List[Task]:
        """
        Get tasks that have reminders coming up in the next specified hours.
        
        Args:
            user_id: User ID to get reminders for
            db: Database session
            hours_ahead: Number of hours ahead to look for reminders
            
        Returns:
            List of tasks with upcoming reminders
        """
        cutoff_time = datetime.now() + timedelta(hours=hours_ahead)
        
        # Query for tasks with due dates within the specified timeframe
        query = select(Task).where(
            Task.user_id == user_id,
            Task.status != TaskStatus.COMPLETED,
            Task.due_date.is_not(None)
        )
        
        result = await db.execute(query)
        tasks = result.scalars().all()
        
        # Filter tasks whose reminder time is within the specified window
        upcoming_tasks = []
        for task in tasks:
            reminder_time = self._calculate_reminder_time(task)
            if reminder_time and datetime.now() <= reminder_time <= cutoff_time:
                upcoming_tasks.append(task)
                
        return upcoming_tasks


# Global instance for use in other modules
reminders_service = RemindersService()