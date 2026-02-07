from fastapi import FastAPI, Request, Query
import logging
from datetime import datetime
import json
from typing import Optional
import uvicorn
import os

logging.basicConfig(
    level="INFO",
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Todo Audit Service",
    description="Maintains audit trail for all task operations",
    version="1.0.0"
)

# In-memory storage for Phase 1 (use database in production)
audit_logs = []

@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "healthy", "service": "audit"}

@app.get("/ready")
async def ready():
    """Readiness check endpoint"""
    return {"status": "ready", "service": "audit"}

@app.get("/dapr/subscribe")
async def subscribe():
    """
    Dapr calls this endpoint to get subscription configuration.
    Returns list of topics this service subscribes to.
    """
    subscriptions = [
        {
            "pubsubname": "kafka-pubsub",
            "topic": "task-events",
            "route": "/audit/task-events"
        },
        {
            "pubsubname": "kafka-pubsub",
            "topic": "audit-log",
            "route": "/audit/audit-log"
        }
    ]
    logger.info(f"Returning subscriptions: {subscriptions}")
    return subscriptions

@app.post("/audit/task-events")
async def audit_task_event(request: Request):
    """Audit task events from Kafka via Dapr"""
    try:
        data = await request.json()
        logger.info(f"Auditing task event: {data}")

        # Extract the actual data from Dapr CloudEvent format
        event_data = data.get("data", data)

        audit_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "event_type": event_data.get("event_type"),
            "user_id": event_data.get("user_id"),
            "task_id": event_data.get("task_id"),
            "task_data": event_data.get("task_data"),
            "metadata": {
                "source": "kafka",
                "topic": "task-events"
            }
        }

        # Store in memory (in production, persist to database)
        audit_logs.append(audit_entry)

        logger.info(f"📝 AUDIT LOG #{len(audit_logs)}: {json.dumps(audit_entry, indent=2)}")

        # TODO: Persist to database
        # In production, insert into audit_logs table:
        # INSERT INTO audit_logs (timestamp, event_type, user_id, task_id, event_data)
        # VALUES (...)

        return {
            "success": True,
            "entry_id": len(audit_logs),
            "message": f"Logged {event_data.get('event_type')} event for task {event_data.get('task_id')}"
        }

    except Exception as e:
        logger.error(f"Error auditing task event: {e}")
        return {"success": False, "error": str(e)}

@app.post("/audit/audit-log")
async def audit_general_event(request: Request):
    """Audit general events from Kafka via Dapr"""
    try:
        data = await request.json()
        logger.info(f"Auditing general event: {data}")

        # Extract the actual data from Dapr CloudEvent format
        event_data = data.get("data", data)

        audit_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "event_data": event_data,
            "metadata": {
                "source": "kafka",
                "topic": "audit-log"
            }
        }

        audit_logs.append(audit_entry)
        logger.info(f"📝 AUDIT LOG #{len(audit_logs)}: {json.dumps(audit_entry, indent=2)}")

        return {
            "success": True,
            "entry_id": len(audit_logs)
        }

    except Exception as e:
        logger.error(f"Error auditing general event: {e}")
        return {"success": False, "error": str(e)}

@app.get("/audit/logs")
async def get_audit_logs(
    user_id: Optional[str] = Query(None, description="Filter by user ID"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of logs to return")
):
    """
    Retrieve audit logs.

    Args:
        user_id: Optional user ID to filter logs
        limit: Maximum number of logs to return (default: 100, max: 1000)

    Returns:
        Dictionary containing logs array and count
    """
    logs = audit_logs

    if user_id:
        logs = [log for log in logs if log.get("user_id") == user_id]

    # Return most recent logs
    filtered_logs = logs[-limit:]

    return {
        "logs": filtered_logs,
        "count": len(filtered_logs),
        "total": len(audit_logs),
        "filtered_by_user": user_id
    }

@app.get("/audit/stats")
async def get_audit_stats():
    """Get audit statistics"""
    event_types = {}
    users = set()

    for log in audit_logs:
        event_type = log.get("event_type", "unknown")
        event_types[event_type] = event_types.get(event_type, 0) + 1

        user_id = log.get("user_id")
        if user_id:
            users.add(user_id)

    return {
        "total_logs": len(audit_logs),
        "event_types": event_types,
        "unique_users": len(users),
        "storage": "in-memory"  # Change to "database" in production
    }

@app.get("/")
async def root():
    """Root endpoint with service information"""
    return {
        "message": "Todo Audit Service",
        "version": "1.0.0",
        "subscriptions": ["task-events", "audit-log"],
        "total_logs": len(audit_logs),
        "status": "running"
    }

if __name__ == "__main__":
    port = int(os.getenv("PORT", "8003"))
    uvicorn.run(app, host="0.0.0.0", port=port)
