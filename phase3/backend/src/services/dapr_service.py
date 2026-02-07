"""
Dapr Service for Todo Intelligence Platform.

Handles interactions with Dapr for distributed application runtime features:
- Pub/Sub with Kafka
- State management
- Service invocation
- Secret management
- Bindings (cron)
"""

import asyncio
import json
from typing import Dict, Any, Optional, List
from dataclasses import dataclass
import httpx
import logging

logger = logging.getLogger(__name__)


@dataclass
class DaprConfig:
    """Configuration for Dapr service."""
    dapr_http_port: int = 3500
    dapr_grpc_port: int = 50001
    app_id: str = "todo-backend"
    app_port: int = 8000


class DaprService:
    """Service to handle Dapr operations."""
    
    def __init__(self, config: DaprConfig = None):
        self.config = config or DaprConfig()
        self.base_url = f"http://localhost:{self.config.dapr_http_port}"
        self.client = httpx.AsyncClient(timeout=httpx.Timeout(30.0))
    
    async def publish_event(self, pubsub_name: str, topic_name: str, data: Dict[str, Any]):
        """
        Publish an event to a Dapr pub/sub component.
        
        Args:
            pubsub_name: Name of the pub/sub component (e.g., "kafka-pubsub")
            topic_name: Name of the topic to publish to
            data: Event data to publish
        """
        try:
            url = f"{self.base_url}/v1.0/publish/{pubsub_name}/{topic_name}"
            response = await self.client.post(url, json=data)
            
            if response.status_code == 200:
                logger.info(f"Event published to {pubsub_name}/{topic_name}")
            else:
                logger.error(f"Failed to publish event: {response.status_code} - {response.text}")
                
        except Exception as e:
            logger.error(f"Error publishing event to {pubsub_name}/{topic_name}: {e}")
            raise
    
    async def get_state(self, store_name: str, key: str) -> Optional[Dict[str, Any]]:
        """
        Get state from a Dapr state store.
        
        Args:
            store_name: Name of the state store component
            key: Key to retrieve
            
        Returns:
            State value or None if not found
        """
        try:
            url = f"{self.base_url}/v1.0/state/{store_name}/{key}"
            response = await self.client.get(url)
            
            if response.status_code == 200:
                return response.json()
            elif response.status_code == 404:
                return None
            else:
                logger.error(f"Failed to get state: {response.status_code} - {response.text}")
                return None
                
        except Exception as e:
            logger.error(f"Error getting state for key {key}: {e}")
            return None
    
    async def save_state(self, store_name: str, key: str, value: Dict[str, Any]):
        """
        Save state to a Dapr state store.
        
        Args:
            store_name: Name of the state store component
            key: Key to save under
            value: Value to save
        """
        try:
            url = f"{self.base_url}/v1.0/state/{store_name}"
            state_entry = {
                "key": key,
                "value": value
            }
            response = await self.client.post(url, json=[state_entry])
            
            if response.status_code == 200:
                logger.info(f"State saved for key {key}")
            else:
                logger.error(f"Failed to save state: {response.status_code} - {response.text}")
                
        except Exception as e:
            logger.error(f"Error saving state for key {key}: {e}")
            raise
    
    async def invoke_service(self, app_id: str, method: str, data: Optional[Dict[str, Any]] = None):
        """
        Invoke another service via Dapr service invocation.
        
        Args:
            app_id: ID of the target service
            method: Method/endpoint to call
            data: Request data
            
        Returns:
            Response from the target service
        """
        try:
            url = f"{self.base_url}/v1.0/invoke/{app_id}/method/{method}"
            response = await self.client.post(url, json=data)
            
            if response.status_code == 200:
                return response.json()
            else:
                logger.error(f"Failed to invoke service: {response.status_code} - {response.text}")
                return None
                
        except Exception as e:
            logger.error(f"Error invoking service {app_id}/{method}: {e}")
            return None
    
    async def get_secret(self, store_name: str, key: str) -> Optional[str]:
        """
        Get a secret from a Dapr secret store.
        
        Args:
            store_name: Name of the secret store component
            key: Secret key to retrieve
            
        Returns:
            Secret value or None if not found
        """
        try:
            url = f"{self.base_url}/v1.0/secrets/{store_name}/{key}"
            response = await self.client.get(url)
            
            if response.status_code == 200:
                secrets = response.json()
                return secrets.get(key)
            elif response.status_code == 404:
                return None
            else:
                logger.error(f"Failed to get secret: {response.status_code} - {response.text}")
                return None
                
        except Exception as e:
            logger.error(f"Error getting secret {key}: {e}")
            return None
    
    async def schedule_binding(self, binding_name: str, operation: str, data: Dict[str, Any]):
        """
        Trigger a Dapr binding operation.
        
        Args:
            binding_name: Name of the binding component
            operation: Operation type (e.g., "create", "get", "list")
            data: Data for the operation
        """
        try:
            url = f"{self.base_url}/v1.0/bindings/{binding_name}"
            request_data = {
                "operation": operation,
                "data": data
            }
            response = await self.client.post(url, json=request_data)
            
            if response.status_code == 200:
                logger.info(f"Binding operation {operation} completed for {binding_name}")
            else:
                logger.error(f"Failed binding operation: {response.status_code} - {response.text}")
                
        except Exception as e:
            logger.error(f"Error in binding operation {operation} for {binding_name}: {e}")
            raise
    
    async def close(self):
        """Close the HTTP client."""
        await self.client.aclose()


# Global instance for use in other modules
dapr_service = DaprService()


# Convenience functions for common operations
async def publish_task_event_dapr(event_type: str, task_data: Dict[str, Any], user_id: str):
    """Publish a task event using Dapr pub/sub."""
    event = {
        "event_type": event_type,
        "task_id": task_data.get("id"),
        "task_data": task_data,
        "user_id": user_id,
        "timestamp": task_data.get("updated_at") or task_data.get("created_at")
    }
    
    await dapr_service.publish_event("kafka-pubsub", "task-events", event)


async def publish_reminder_event_dapr(task_id: int, title: str, due_at: str, remind_at: str, user_id: str):
    """Publish a reminder event using Dapr pub/sub."""
    event = {
        "task_id": task_id,
        "title": title,
        "due_at": due_at,
        "remind_at": remind_at,
        "user_id": user_id
    }
    
    await dapr_service.publish_event("kafka-pubsub", "reminders", event)


async def get_user_conversation_state(user_id: str, conversation_id: str) -> Optional[Dict[str, Any]]:
    """Get conversation state using Dapr state management."""
    key = f"conversation-{user_id}-{conversation_id}"
    return await dapr_service.get_state("statestore", key)


async def save_user_conversation_state(user_id: str, conversation_id: str, state: Dict[str, Any]):
    """Save conversation state using Dapr state management."""
    key = f"conversation-{user_id}-{conversation_id}"
    await dapr_service.save_state("statestore", key, state)


async def get_api_key_secret() -> Optional[str]:
    """Get API key from Dapr secret store."""
    return await dapr_service.get_secret("kubernetes-secrets", "openai-api-key")


async def schedule_reminder_binding(task_id: int, remind_at: str, user_id: str):
    """Schedule a reminder using Dapr bindings."""
    data = {
        "task_id": task_id,
        "remind_at": remind_at,
        "user_id": user_id
    }
    
    await dapr_service.schedule_binding("reminder-scheduler", "create", data)