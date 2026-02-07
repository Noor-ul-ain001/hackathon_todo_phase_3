# Event-Driven Architecture Design for Todo Intelligence Platform

**Version**: 1.0.0  
**Created**: 2026-01-12  
**Status**: Active Specification  
**Phase**: Phase V - Advanced Cloud Deployment

## Overview

This document outlines the event-driven architecture for the Todo Intelligence Platform, integrating Apache Kafka for messaging and Dapr for distributed application runtime. The architecture transforms the existing CRUD application into an event-driven system with loose coupling between services.

## Architecture Components

### 1. Core Services

#### 1.1 Task Service (Backend API)
- **Role**: Primary task management service
- **Responsibilities**:
  - Handle all task CRUD operations
  - Publish events to Kafka via Dapr
  - Subscribe to relevant events from Kafka via Dapr
  - Integrate with MCP tools for database operations

#### 1.2 Recurring Task Service
- **Role**: Manages recurring tasks
- **Responsibilities**:
  - Listen for completed recurring tasks
  - Create next occurrence when current is completed
  - Schedule recurring task events

#### 1.3 Notification Service
- **Role**: Handles user notifications
- **Responsibilities**:
  - Listen for reminder events
  - Send notifications via email/push
  - Manage notification preferences

#### 1.4 Audit Service
- **Role**: Maintains activity history
- **Responsibilities**:
  - Listen to all task events
  - Store complete audit trail
  - Provide audit querying capabilities

#### 1.5 WebSocket Service
- **Role**: Real-time client synchronization
- **Responsibilities**:
  - Listen for task update events
  - Broadcast changes to connected clients
  - Manage WebSocket connections

### 2. Messaging Infrastructure

#### 2.1 Apache Kafka
- **Purpose**: Event streaming platform
- **Topics**:
  - `task-events`: All task CRUD operations
  - `reminders`: Scheduled reminder triggers
  - `task-updates`: Real-time client sync
  - `audit-log`: Events for audit trail

#### 2.2 Dapr Pub/Sub Component
- **Purpose**: Abstract Kafka access
- **Configuration**: `kafka-pubsub` component
- **Benefits**: 
  - Eliminate direct Kafka client code
  - Enable easy swapping of message brokers
  - Simplify event publishing/subscribing

### 3. State Management

#### 3.1 PostgreSQL (Neon)
- **Purpose**: Primary data store
- **Tables**: users, tasks, conversations, messages
- **Additional**: task_tags for tagging functionality

#### 3.2 Dapr State Store
- **Purpose**: Conversation state and caching
- **Configuration**: `statestore` component
- **Benefits**:
  - Abstract database access for state
  - Enable easy swapping of state stores
  - Provide consistent state operations

### 4. Service Communication

#### 4.1 Dapr Service Invocation
- **Purpose**: Service-to-service communication
- **Benefits**:
  - Built-in service discovery
  - Automatic retries and circuit breaking
  - mTLS encryption

#### 4.2 Dapr Secret Management
- **Purpose**: Secure credential management
- **Configuration**: `kubernetes-secrets` component
- **Benefits**:
  - Secure access to API keys and credentials
  - Centralized secret management
  - Environment-agnostic secret access

## Event Flows

### 1. Task Creation Flow
```
User creates task → Task Service → MCP Tool → Database INSERT
                                    ↓
Task Service → Dapr Pub/Sub → Kafka → Audit Service (log event)
                                    ↓
                              Recurring Task Service (process if recurring)
                                    ↓
                              WebSocket Service (broadcast to clients)
```

### 2. Reminder Flow
```
Task with due date created → Task Service → Schedule reminder via Dapr Jobs API
                                                    ↓
Dapr Jobs API → Executes at scheduled time → Publish reminder event to Kafka
                                                    ↓
Notification Service → Receive event → Send user notification
```

### 3. Recurring Task Flow
```
Recurring task completed → Task Service → Publish completion event to Kafka
                                                    ↓
Recurring Task Service → Receive event → Create next occurrence → Publish creation event
                                                    ↓
Audit Service → Log new occurrence
WebSocket Service → Broadcast new task to clients
```

### 4. Task Update Flow
```
User updates task → Task Service → MCP Tool → Database UPDATE
                                    ↓
Task Service → Dapr Pub/Sub → Kafka → Audit Service (log event)
                                    ↓
                              WebSocket Service (broadcast to clients)
```

## Dapr Component Configurations

### 1. Kafka Pub/Sub Component
```yaml
apiVersion: dapr.io/v1alpha1
kind: Component
metadata:
  name: kafka-pubsub
spec:
  type: pubsub.kafka
  version: v1
  metadata:
    - name: brokers
      value: "kafka:9092"  # In-cluster address
    - name: consumerGroup
      value: "todo-application"
    - name: authType
      value: "none"
```

### 2. PostgreSQL State Store Component
```yaml
apiVersion: dapr.io/v1alpha1
kind: Component
metadata:
  name: statestore
spec:
  type: state.postgresql
  version: v1
  metadata:
    - name: connectionString
      secretKeyRef:
        name: postgresql-connection-string
        key: connectionString
    - name: actorStateStore
      value: "true"
```

### 3. Kubernetes Secrets Component
```yaml
apiVersion: dapr.io/v1alpha1
kind: Component
metadata:
  name: kubernetes-secrets
spec:
  type: secretstores.kubernetes
  version: v1
```

### 4. Dapr Job Scheduler Component
```yaml
apiVersion: dapr.io/v1alpha1
kind: Component
metadata:
  name: job-scheduler
spec:
  type: scheduler.custom
  version: v1
  metadata:
    - name: schedulerAddress
      value: "dapr-scheduler:50005"
```

## Service Implementations

### 1. Task Service (Enhanced)
```python
# Enhanced task service with Kafka integration via Dapr
import httpx
from fastapi import FastAPI, Depends
from sqlmodel import Session
from typing import Dict, Any

app = FastAPI()

# Kafka event publisher via Dapr
async def publish_task_event(event_type: str, task_data: Dict[Any], user_id: str):
    async with httpx.AsyncClient() as client:
        event_payload = {
            "event_type": event_type,
            "task_id": task_data.get("id"),
            "task_data": task_data,
            "user_id": user_id,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        await client.post(
            f"http://localhost:3500/v1.0/publish/kafka-pubsub/task-events",
            json=event_payload
        )

# Enhanced create task endpoint
@app.post("/api/{user_id}/tasks")
async def create_task_with_events(user_id: str, task_data: TaskCreate):
    # Create task via MCP
    task_result = await mcp_call("add_task", {
        "user_id": user_id,
        "title": task_data.title,
        "description": task_data.description,
        # ... other fields
    })
    
    # Publish event to Kafka via Dapr
    await publish_task_event("created", task_result, user_id)
    
    return task_result
```

### 2. Recurring Task Service
```python
# Recurring task service implementation
import asyncio
import json
from dapr.ext.actor import Actor, actormethod
from dapr.clients import DaprClient

class RecurringTaskActor(Actor):
    def __init__(self, ctx, actor_type, actor_id, state_provider, log):
        super().__init__(ctx, actor_type, actor_id, state_provider, log)
        
    async def on_activate(self):
        # Subscribe to recurring task completion events
        pass
    
    @actormethod(name="ProcessCompletedRecurringTask")
    async def process_completed_recurring_task(self, task_data: str) -> str:
        task_info = json.loads(task_data)
        
        # Create next occurrence based on recurrence pattern
        next_task = create_next_occurrence(task_info)
        
        # Publish event for new task creation
        async with DaprClient() as d:
            await d.publish_event(
                pubsub_name="kafka-pubsub",
                topic_name="task-events",
                data=json.dumps({
                    "event_type": "created",
                    "task_id": next_task.id,
                    "task_data": next_task.dict(),
                    "user_id": task_info["user_id"],
                    "timestamp": datetime.utcnow().isoformat(),
                    "is_recurring_spawn": True
                })
            )
        
        return "Success"
```

### 3. Notification Service
```python
# Notification service implementation
from fastapi import FastAPI
import asyncio

app = FastAPI()

@app.post("/notifications/handle-reminder")
async def handle_reminder_webhook(reminder_data: dict):
    # Send notification to user based on their preferences
    user_id = reminder_data["user_id"]
    task_title = reminder_data["title"]
    due_at = reminder_data["due_at"]
    
    # Determine notification method (email, push, SMS)
    notification_method = get_user_notification_preference(user_id)
    
    if notification_method == "email":
        await send_email_reminder(user_id, task_title, due_at)
    elif notification_method == "push":
        await send_push_notification(user_id, task_title, due_at)
    
    return {"status": "notification_sent"}

# Subscribe to reminder events from Kafka via Dapr
@app.on_event('startup')
async def startup_event():
    # Setup Kafka subscription via Dapr
    pass
```

## Deployment Architecture

### 1. Local Deployment (Minikube)
```
┌──────────────────────────────────────────────────────────────────────────────────────┐
│                              MINIKUBE CLUSTER                                       │
│                                                                                       │
│  ┌─────────────────────┐   ┌─────────────────────┐   ┌─────────────────────┐        │
│  │    Frontend Pod     │   │    Backend Pod      │   │  Notification Pod   │        │
│  │ ┌───────┐ ┌───────┐ │   │ ┌───────┐ ┌───────┐ │   │ ┌───────┐ ┌───────┐ │        │
│  │ │ Next  │ │ Dapr  │ │   │ │FastAPI│ │ Dapr  │ │   │ │Notif  │ │ Dapr  │ │        │
│  │ │  App  │◀┼▶Sidecar│ │   │ │+ MCP  │◀┼▶Sidecar│ │   │ │Service│◀┼▶Sidecar│ │        │
│  │ └───────┘ └───────┘ │   │ └───────┘ └───────┘ │   │ └───────┘ └───────┘ │        │
│  └──────────┬──────────┘   └──────────┬──────────┘   └──────────┬──────────┘        │
│             │                         │                         │                    │
│             └─────────────────────────┼─────────────────────────┘                    │
│                                       │                                              │
│                          ┌────────────▼────────────┐                                 │
│                          │    DAPR COMPONENTS      │                                 │
│                          │  ┌──────────────────┐   │                                 │
│                          │  │ pubsub.kafka     │───┼────▶ Kafka (Strimzi)           │
│                          │  ├──────────────────┤   │                                 │
│                          │  │ state.postgresql │───┼────▶ Neon DB (local)           │
│                          │  ├──────────────────┤   │                                 │
│                          │  │ scheduler        │   │  (Scheduled triggers)           │
│                          │  ├──────────────────┤   │                                 │
│                          │  │ secretstores.k8s │   │  (API keys, credentials)        │
│                          │  └──────────────────┘   │                                 │
│                          └─────────────────────────┘                                 │
└──────────────────────────────────────────────────────────────────────────────────────┘
```

### 2. Cloud Deployment (AKS/GKE)
```
┌──────────────────────────────────────────────────────────────────────────────────────┐
│                           PRODUCTION KUBERNETES CLUSTER                              │
│                                                                                       │
│  ┌─────────────────────┐   ┌─────────────────────┐   ┌─────────────────────┐        │
│  │    Frontend Pod     │   │    Backend Pod      │   │  Notification Pod   │        │
│  │ ┌───────┐ ┌───────┐ │   │ ┌───────┐ ┌───────┐ │   │ ┌───────┐ ┌───────┐ │        │
│  │ │ Next  │ │ Dapr  │ │   │ │FastAPI│ │ Dapr  │ │   │ │Notif  │ │ Dapr  │ │        │
│  │ │  App  │◀┼▶Sidecar│ │   │ │+ MCP  │◀┼▶Sidecar│ │   │ │Service│◀┼▶Sidecar│ │        │
│  │ └───────┘ └───────┘ │   │ └───────┘ └───────┘ │   │ └───────┘ └───────┘ │        │
│  └──────────┬──────────┘   └──────────┬──────────┘   └──────────┬──────────┘        │
│             │                         │                         │                    │
│             └─────────────────────────┼─────────────────────────┘                    │
│                                       │                                              │
│                          ┌────────────▼────────────┐                                 │
│                          │    DAPR COMPONENTS      │                                 │
│                          │  ┌──────────────────┐   │                                 │
│                          │  │ pubsub.kafka     │───┼────▶ Redpanda Cloud            │
│                          │  ├──────────────────┤   │                                 │
│                          │  │ state.postgresql │───┼────▶ Neon DB (managed)         │
│                          │  ├──────────────────┤   │                                 │
│                          │  │ scheduler        │   │  (Scheduled triggers)           │
│                          │  ├──────────────────┤   │                                 │
│                          │  │ secretstores.k8s │   │  (API keys, credentials)        │
│                          │  └──────────────────┘   │                                 │
│                          └─────────────────────────┘                                 │
└──────────────────────────────────────────────────────────────────────────────────────┘
```

## Security Architecture

### 1. Network Security
- **Kubernetes Network Policies**: Restrict communication between pods
- **Dapr mTLS**: Encrypt all service-to-service communication
- **API Gateway**: Centralized access control and rate limiting

### 2. Data Security
- **Encryption at Rest**: Database encryption for sensitive data
- **Encryption in Transit**: TLS for all communications
- **Dapr Secret Store**: Secure credential management

### 3. Access Control
- **RBAC**: Role-based access control for Kubernetes resources
- **JWT Validation**: Token-based authentication for API access
- **Dapr Scopes**: Limit component access per application

## Monitoring and Observability

### 1. Distributed Tracing
- **OpenTelemetry**: Trace requests across services
- **Jaeger/Zipkin**: Visualize request flows
- **Correlation IDs**: Track events across services

### 2. Metrics Collection
- **Prometheus**: Collect application and infrastructure metrics
- **Dapr Metrics**: Monitor Dapr runtime performance
- **Kafka Metrics**: Monitor message queue performance

### 3. Logging
- **Structured Logging**: JSON logs with consistent format
- **Centralized Aggregation**: ELK stack for log analysis
- **Log Correlation**: Link logs to requests and events

## Performance Considerations

### 1. Scalability
- **Horizontal Pod Autoscaling**: Scale services based on load
- **Kafka Partitioning**: Distribute messages across partitions
- **Database Connection Pooling**: Optimize database connections

### 2. Resilience
- **Circuit Breakers**: Prevent cascading failures
- **Retry Logic**: Handle transient failures gracefully
- **Dead Letter Queues**: Handle undeliverable messages

### 3. Efficiency
- **Event Filtering**: Subscribe only to relevant events
- **Batch Processing**: Process events in batches when possible
- **Caching**: Cache frequently accessed data

## Implementation Roadmap

### Phase 1: Infrastructure Setup
1. Set up Kafka cluster (local with Strimzi, cloud with Redpanda)
2. Install Dapr on Kubernetes
3. Configure Dapr components (pub/sub, state, secrets)

### Phase 2: Service Development
1. Enhance Task Service with event publishing
2. Develop Recurring Task Service
3. Develop Notification Service
4. Develop Audit Service
5. Develop WebSocket Service

### Phase 3: Integration
1. Connect services to Kafka via Dapr
2. Implement event handlers
3. Test event flows

### Phase 4: Deployment
1. Deploy to Minikube
2. Deploy to cloud Kubernetes
3. Set up monitoring and alerting

## Success Criteria

### Functional Requirements
- [ ] All services communicate via events
- [ ] Recurring tasks work as expected
- [ ] Notifications sent on schedule
- [ ] Audit trail maintained
- [ ] Real-time sync works

### Non-Functional Requirements
- [ ] System handles expected load
- [ ] Event delivery is reliable
- [ ] Services are resilient to failures
- [ ] Security requirements met
- [ ] Performance targets achieved