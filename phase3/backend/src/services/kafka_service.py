"""
Kafka Service for Todo Intelligence Platform.

Handles publishing and consuming events via Kafka for event-driven architecture.
"""

import asyncio
import json
from typing import Dict, Any, Callable, Optional
from aiokafka import AIOKafkaProducer, AIOKafkaConsumer
from pydantic import BaseModel
import logging

# Import settings for configuration
from src.config import settings

logger = logging.getLogger(__name__)


class KafkaService:
    """Service to handle Kafka operations."""
    
    def __init__(self, bootstrap_servers: str = "localhost:9092"):
        self.bootstrap_servers = bootstrap_servers
        self.producer: Optional[AIOKafkaProducer] = None
        self.consumer: Optional[AIOKafkaConsumer] = None
    
    async def start_producer(self):
        """Start the Kafka producer."""
        self.producer = AIOKafkaProducer(
            bootstrap_servers=self.bootstrap_servers,
            value_serializer=lambda v: json.dumps(v).encode('utf-8'),
            key_serializer=lambda k: k.encode('utf-8') if k else None
        )
        await self.producer.start()
        logger.info("Kafka producer started")
    
    async def stop_producer(self):
        """Stop the Kafka producer."""
        if self.producer:
            await self.producer.stop()
            logger.info("Kafka producer stopped")
    
    async def start_consumer(self, topic: str, group_id: str):
        """Start the Kafka consumer."""
        self.consumer = AIOKafkaConsumer(
            topic,
            bootstrap_servers=self.bootstrap_servers,
            group_id=group_id,
            value_deserializer=lambda m: json.loads(m.decode('utf-8')),
            key_deserializer=lambda k: k.decode('utf-8') if k else None
        )
        await self.consumer.start()
        logger.info(f"Kafka consumer started for topic {topic}")
    
    async def stop_consumer(self):
        """Stop the Kafka consumer."""
        if self.consumer:
            await self.consumer.stop()
            logger.info("Kafka consumer stopped")
    
    async def publish_event(self, topic: str, event_data: Dict[str, Any], key: Optional[str] = None):
        """Publish an event to a Kafka topic."""
        if not self.producer:
            raise RuntimeError("Kafka producer not started")
        
        try:
            await self.producer.send_and_wait(topic, value=event_data, key=key)
            logger.info(f"Event published to topic {topic}")
        except Exception as e:
            logger.error(f"Failed to publish event to topic {topic}: {e}")
            raise
    
    async def consume_events(self, handler: Callable[[Dict[str, Any]], None]):
        """Consume events from the Kafka topic."""
        if not self.consumer:
            raise RuntimeError("Kafka consumer not started")
        
        try:
            async for msg in self.consumer:
                try:
                    event_data = msg.value
                    await handler(event_data)
                except Exception as e:
                    logger.error(f"Error processing message: {e}")
        except Exception as e:
            logger.error(f"Error consuming messages: {e}")


# Global instance for use in other modules
# Initialize with settings bootstrap servers
kafka_service = KafkaService(bootstrap_servers=settings.kafka_bootstrap_servers)


# Event schemas
class TaskEvent(BaseModel):
    """Schema for task events."""
    event_type: str  # "created", "updated", "completed", "deleted"
    task_id: int
    task_data: Dict[str, Any]
    user_id: str
    timestamp: str


class ReminderEvent(BaseModel):
    """Schema for reminder events."""
    task_id: int
    title: str
    due_at: str
    remind_at: str
    user_id: str


# Predefined topics (now loaded from settings)
TASK_EVENTS_TOPIC = settings.kafka_topics_task_events
REMINDERS_TOPIC = settings.kafka_topics_reminders
TASK_UPDATES_TOPIC = settings.kafka_topics_task_updates
AUDIT_LOG_TOPIC = settings.kafka_topics_audit_log


async def publish_task_event(event_type: str, task_data: Dict[str, Any], user_id: str):
    """Publish a task event to the task-events topic."""
    # Check if Kafka is enabled
    if not settings.kafka_enabled:
        logger.debug("Kafka disabled, skipping event publication")
        return

    try:
        event = TaskEvent(
            event_type=event_type,
            task_id=task_data.get("id"),
            task_data=task_data,
            user_id=user_id,
            timestamp=task_data.get("updated_at") or task_data.get("created_at")
        )

        await kafka_service.publish_event(
            topic=TASK_EVENTS_TOPIC,
            event_data=event.dict(),
            key=str(task_data.get("id"))
        )
        logger.info(f"✅ Published {event_type} event for task {task_data.get('id')}")
    except Exception as e:
        logger.error(f"❌ Failed to publish task event: {e}")
        # Don't raise - graceful degradation


async def publish_reminder_event(task_id: int, title: str, due_at: str, remind_at: str, user_id: str):
    """Publish a reminder event to the reminders topic."""
    # Check if Kafka is enabled
    if not settings.kafka_enabled:
        logger.debug("Kafka disabled, skipping reminder event publication")
        return

    try:
        event = ReminderEvent(
            task_id=task_id,
            title=title,
            due_at=due_at,
            remind_at=remind_at,
            user_id=user_id
        )

        await kafka_service.publish_event(
            topic=REMINDERS_TOPIC,
            event_data=event.dict(),
            key=str(task_id)
        )
        logger.info(f"✅ Published reminder event for task {task_id}")
    except Exception as e:
        logger.error(f"❌ Failed to publish reminder event: {e}")
        # Don't raise - graceful degradation


async def publish_task_update_event(task_data: Dict[str, Any], user_id: str):
    """Publish a task update event to the task-updates topic."""
    event = TaskEvent(
        event_type="updated",
        task_id=task_data.get("id"),
        task_data=task_data,
        user_id=user_id,
        timestamp=task_data.get("updated_at")
    )
    
    await kafka_service.publish_event(
        topic=TASK_UPDATES_TOPIC,
        event_data=event.dict(),
        key=str(task_data.get("id"))
    )