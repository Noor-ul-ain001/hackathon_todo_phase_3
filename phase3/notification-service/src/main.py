from fastapi import FastAPI, Request
import logging
import uvicorn
import os

logging.basicConfig(
    level="INFO",
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Todo Notification Service",
    description="Handles notifications for todo tasks",
    version="1.0.0"
)

@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "healthy", "service": "notification"}

@app.get("/ready")
async def ready():
    """Readiness check endpoint"""
    return {"status": "ready", "service": "notification"}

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
            "route": "/notifications/task-events"
        },
        {
            "pubsubname": "kafka-pubsub",
            "topic": "reminders",
            "route": "/notifications/reminders"
        }
    ]
    logger.info(f"Returning subscriptions: {subscriptions}")
    return subscriptions

@app.post("/notifications/task-events")
async def handle_task_event(request: Request):
    """Handle task events from Kafka via Dapr"""
    try:
        data = await request.json()
        logger.info(f"Received task event: {data}")

        # Extract the actual data from Dapr CloudEvent format
        event_data = data.get("data", data)

        event_type = event_data.get("event_type")
        task_data = event_data.get("task_data", {})
        task_id = event_data.get("task_id")
        user_id = event_data.get("user_id")
        task_title = task_data.get("title", "Unknown")
        task_priority = task_data.get("priority", "low")

        logger.info(
            f"Processing task {event_type} event - "
            f"Task ID: {task_id}, Title: {task_title}, "
            f"Priority: {task_priority}, User: {user_id}"
        )

        # For high-priority tasks, log prominently
        if task_priority == "high" and event_type == "created":
            logger.info(f"🚨 HIGH PRIORITY task created: {task_title}")

        # TODO: Implement actual notification sending
        # - Send email via SendGrid/AWS SES
        # - Send push notification via Firebase/OneSignal
        # - Send SMS via Twilio

        return {"success": True, "message": f"Processed {event_type} event for task {task_id}"}

    except Exception as e:
        logger.error(f"Error handling task event: {e}")
        return {"success": False, "error": str(e)}

@app.post("/notifications/reminders")
async def handle_reminder(request: Request):
    """Handle reminder events from Kafka via Dapr"""
    try:
        data = await request.json()
        logger.info(f"Received reminder event: {data}")

        # Extract the actual data from Dapr CloudEvent format
        event_data = data.get("data", data)

        task_id = event_data.get("task_id")
        task_title = event_data.get("title")
        due_at = event_data.get("due_at")
        remind_at = event_data.get("remind_at")
        user_id = event_data.get("user_id")

        logger.info(
            f"⏰ REMINDER: Task '{task_title}' (ID: {task_id}) is due at {due_at}. "
            f"User: {user_id}, Reminder time: {remind_at}"
        )

        # TODO: Implement actual notification sending
        # - Send reminder email
        # - Send push notification
        # - Send SMS

        return {"success": True, "message": f"Processed reminder for task {task_id}"}

    except Exception as e:
        logger.error(f"Error handling reminder: {e}")
        return {"success": False, "error": str(e)}

@app.get("/")
async def root():
    """Root endpoint with service information"""
    return {
        "message": "Todo Notification Service",
        "version": "1.0.0",
        "subscriptions": ["task-events", "reminders"],
        "status": "running"
    }

if __name__ == "__main__":
    port = int(os.getenv("PORT", "8002"))
    uvicorn.run(app, host="0.0.0.0", port=port)
