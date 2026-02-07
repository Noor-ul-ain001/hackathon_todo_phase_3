# Advanced Cloud Deployment Specification

**Version**: 1.0.0  
**Created**: 2026-01-12  
**Status**: Active Specification  
**Phase**: Phase V - Advanced Cloud Deployment

## Objective

Implement advanced features and deploy first on Minikube locally and then to production-grade Kubernetes on Azure/Google Cloud/Oracle with Kafka within Kubernetes Cluster or with a managed service like Redpanda Cloud.

## Requirements

### Part A: Advanced Features
1. Implement all Advanced Level features (Recurring Tasks, Due Dates & Reminders)
2. Implement Intermediate Level features (Priorities, Tags, Search, Filter, Sort)
3. Add event-driven architecture with Kafka
4. Implement Dapr for distributed application runtime

### Part B: Local Deployment
1. Deploy to Minikube
2. Deploy Dapr on Minikube use Full Dapr: Pub/Sub, State, Bindings (cron), Secrets, Service Invocation

### Part C: Cloud Deployment
1. Deploy to Azure (AKS)/Google Cloud (GKE)
2. Deploy Dapr on GKE/AKS use Full Dapr: Pub/Sub, State, Bindings (cron), Secrets, Service Invocation
3. Use Kafka on Confluent/Redpanda Cloud
4. Set up CI/CD pipeline using Github Actions
5. Configure monitoring and logging

## Architecture Overview

```
┌──────────────────────────────────────────────────────────────────────────────────────┐
│                              KUBERNETES CLUSTER                                       │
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
│                          │  │ pubsub.kafka     │───┼────▶ Cluster Kafka             │
│                          │  ├──────────────────┤   │                                 │
│                          │  │ state.postgresql │───┼────▶ Neon DB                    │
│                          │  ├──────────────────┤   │                                 │
│                          │  │ scheduler        │   │  (Scheduled triggers)           │
│                          │  ├──────────────────┤   │                                 │
│                          │  │ secretstores.k8s │   │  (API keys, credentials)        │
│                          │  └──────────────────┘   │                                 │
│                          └─────────────────────────┘                                 │
└──────────────────────────────────────────────────────────────────────────────────────┘
```

## Detailed Feature Specifications

### 1. Advanced Level Features

#### 1.1 Recurring Tasks
- **Feature**: Tasks that repeat on a schedule (daily, weekly, monthly, yearly)
- **Database Changes**: Add `recurrence_pattern` field to tasks table
- **Implementation**: 
  - New task field: `recurrence_pattern` (JSONB with frequency, interval, end_date)
  - Recurring task service that listens to Kafka for completed recurring tasks
  - Creates next occurrence when current one is completed

#### 1.2 Due Dates & Reminders
- **Feature**: Automated reminders for upcoming due dates
- **Implementation**:
  - Reminder service that schedules notifications via Dapr Jobs API
  - Kafka topic for reminder events
  - Notification service to send reminders via email/push

### 2. Intermediate Level Features

#### 2.1 Priorities
- **Current Status**: Already implemented (low, medium, high)
- **Enhancement**: Priority escalation based on due date proximity

#### 2.2 Tags
- **Feature**: Ability to tag tasks with custom labels
- **Database Changes**: Create `task_tags` table with many-to-many relationship
- **API**: Add tag management endpoints

#### 2.3 Search
- **Feature**: Full-text search across task titles and descriptions
- **Implementation**: Use PostgreSQL full-text search capabilities
- **API**: Add search endpoint with query parameter

#### 2.4 Filter
- **Feature**: Filter tasks by various criteria (status, priority, due date, tags)
- **API**: Enhanced list_tasks endpoint with filter parameters

#### 2.5 Sort
- **Feature**: Sort tasks by various criteria (due date, priority, creation date)
- **API**: Enhanced list_tasks endpoint with sort parameters

### 3. Event-Driven Architecture with Kafka

#### 3.1 Kafka Topics
| Topic | Producer | Consumer | Purpose |
|-------|----------|----------|---------|
| task-events | Chat API (MCP Tools) | Recurring Task Service, Audit Service | All task CRUD operations |
| reminders | Chat API (when due date set) | Notification Service | Scheduled reminder triggers |
| task-updates | Chat API | WebSocket Service | Real-time client sync |

#### 3.2 Event Schemas

##### Task Event Schema
```json
{
  "event_type": "string",
  "task_id": "integer",
  "task_data": "object",
  "user_id": "string",
  "timestamp": "datetime"
}
```

##### Reminder Event Schema
```json
{
  "task_id": "integer",
  "title": "string",
  "due_at": "datetime",
  "remind_at": "datetime",
  "user_id": "string"
}
```

### 4. Dapr Integration

#### 4.1 Dapr Building Blocks Used
| Building Block | Use Case in Todo App |
|----------------|---------------------|
| Pub/Sub | Kafka abstraction – publish/subscribe without Kafka client code |
| State Management | Conversation state storage (alternative to direct DB calls) |
| Service Invocation | Frontend → Backend communication with built-in retries |
| Bindings | Cron triggers for scheduled reminders |
| Secrets Management | Store API keys, DB credentials securely |

#### 4.2 Dapr Components Configuration

##### Kafka Pub/Sub Component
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
      value: "kafka:9092"
    - name: consumerGroup
      value: "todo-service"
```

##### PostgreSQL State Store Component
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
      value: "host=neon.db user=... password=... dbname=todo"
```

##### Kubernetes Secrets Component
```yaml
apiVersion: dapr.io/v1alpha1
kind: Component
metadata:
  name: kubernetes-secrets
spec:
  type: secretstores.kubernetes
  version: v1
```

## Deployment Architecture

### Local Deployment (Minikube)
- Minikube cluster with Dapr installed
- Self-hosted Kafka using Strimzi operator
- PostgreSQL database (Neon or local)
- Frontend and backend services with Dapr sidecars

### Cloud Deployment (AKS/GKE)
- Production-grade Kubernetes cluster
- Managed Kafka service (Redpanda Cloud or Confluent)
- Dapr in production configuration
- Monitoring and logging with Prometheus/Grafana and ELK stack
- CI/CD pipeline with GitHub Actions

## Infrastructure as Code

### Helm Charts
- Main application chart with all components
- Dapr chart for Dapr runtime
- Kafka chart (Strimzi for local, external reference for cloud)
- Monitoring chart with Prometheus/Grafana

### Kubernetes Manifests
- Deployment configurations for all services
- Service configurations for internal/external access
- ConfigMaps and Secrets for configuration
- RBAC configurations for security

## CI/CD Pipeline

### GitHub Actions Workflow
1. Code pushed to repository
2. Automated tests run
3. Security scanning performed
4. Build Docker images
5. Push to container registry
6. Deploy to staging environment
7. Run integration tests
8. Deploy to production on merge to main

## Monitoring and Logging

### Metrics Collection
- Application metrics via Prometheus
- Kubernetes cluster metrics
- Dapr runtime metrics
- Kafka metrics

### Logging
- Structured logging with correlation IDs
- Centralized log aggregation with ELK stack
- Log rotation and retention policies

### Alerting
- Health check endpoints
- Custom alert rules for key metrics
- On-call rotation for incidents

## Security Considerations

### Network Security
- Network policies to restrict pod communication
- TLS encryption for all internal communication
- API gateway with rate limiting

### Data Security
- Encryption at rest for database
- Encryption in transit for all communications
- Secure secret management with Dapr

### Access Control
- Role-based access control (RBAC)
- JWT token validation
- API key management

## Performance Requirements

### Scalability
- Horizontal pod autoscaling based on CPU/memory
- Database connection pooling
- Caching layer for frequently accessed data

### Latency
- Sub-second response times for API calls
- Efficient Kafka producer/consumer patterns
- Optimized database queries with proper indexing

## Testing Strategy

### Unit Tests
- Individual function/unit testing
- Mock external dependencies
- Code coverage requirements (>80%)

### Integration Tests
- End-to-end API testing
- Kafka producer/consumer testing
- Database integration testing

### Load Testing
- Simulate concurrent users
- Stress test Kafka and database
- Performance benchmarking

## Rollback Strategy

### Blue-Green Deployment
- Maintain two identical production environments
- Switch traffic between environments
- Quick rollback capability

### Database Migrations
- Safe migration patterns
- Rollback scripts for each migration
- Backup before major schema changes

## Success Criteria

### Functional Requirements
- [ ] All advanced features implemented and tested
- [ ] Event-driven architecture operational
- [ ] Dapr integration complete
- [ ] Local deployment on Minikube working
- [ ] Cloud deployment on AKS/GKE working
- [ ] CI/CD pipeline operational
- [ ] Monitoring and logging configured

### Non-Functional Requirements
- [ ] System performs under expected load
- [ ] Security scanning passes
- [ ] All tests pass consistently
- [ ] Documentation complete
- [ ] Deployment scripts verified

## Timeline

| Phase | Duration | Deliverables |
|-------|----------|--------------|
| Specification & Planning | 2 days | Complete specs, architecture diagrams |
| Local Development | 5 days | Working local deployment with Kafka/Dapr |
| Testing & Refinement | 3 days | Unit/integration tests, bug fixes |
| Cloud Deployment Setup | 3 days | AKS/GKE cluster, CI/CD pipeline |
| Production Deployment | 2 days | Deploy to cloud, monitoring setup |
| Documentation & Handoff | 1 day | Complete documentation |

**Total Estimated Duration**: 16 days