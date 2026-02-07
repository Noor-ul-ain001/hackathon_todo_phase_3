# Todo Chatbot Helm Chart

This Helm chart deploys the Todo Chatbot application, which consists of:
- Frontend: Next.js application
- Backend: FastAPI application
- Database: PostgreSQL

## Prerequisites

Before installing this chart, ensure you have the following tools installed:
- Docker Desktop (with Gordon AI Agent enabled)
- Minikube
- kubectl
- Helm 3

## Installation

1. Start Minikube:
```bash
minikube start
```

2. Navigate to the Helm chart directory:
```bash
cd helm/todo-chatbot
```

3. Install the chart:
```bash
helm install todo-chatbot .
```

## Configuration

The following table lists the configurable parameters of the todo-chatbot chart and their default values.

| Parameter                      | Description                                     | Default                             |
| ------------------------------ | ----------------------------------------------- | ----------------------------------- |
| `replicaCount`                 | Number of replicas for each service             | `1`                                 |
| `imagePullPolicy`              | Image pull policy                               | `IfNotPresent`                      |
| `imageTag`                     | Override the image tag                          | `""`                                |
| `backend.image.repository`     | Backend image repository                        | `todo-backend`                      |
| `backend.image.tag`            | Backend image tag                               | `""`                                |
| `backend.service.type`         | Backend service type                            | `ClusterIP`                         |
| `backend.service.port`         | Backend service port                            | `8000`                              |
| `backend.env.DATABASE_URL`     | Database connection URL                         | `"postgresql://..."`               |
| `backend.env.OPENAI_API_KEY`   | OpenAI API key                                  | `""`                                |
| `backend.env.CORS_ORIGINS`     | Allowed CORS origins                            | `'["http://localhost:3000", ...]'`  |
| `backend.resources.limits.cpu` | Backend CPU resource limit                      | `500m`                              |
| `backend.resources.limits.memory` | Backend memory resource limit                | `512Mi`                             |
| `frontend.image.repository`    | Frontend image repository                       | `todo-frontend`                     |
| `frontend.image.tag`           | Frontend image tag                              | `""`                                |
| `frontend.service.type`        | Frontend service type                           | `LoadBalancer`                      |
| `frontend.service.port`        | Frontend service port                           | `3000`                              |
| `frontend.env.NEXT_PUBLIC_API_URL` | Frontend API URL environment variable       | `"http://backend-service:8000"`     |
| `frontend.resources.limits.cpu` | Frontend CPU resource limit                    | `300m`                              |
| `frontend.resources.limits.memory` | Frontend memory resource limit               | `256Mi`                             |
| `database.image.repository`    | Database image repository                       | `postgres`                          |
| `database.image.tag`           | Database image tag                              | `"15-alpine"`                       |
| `database.service.type`        | Database service type                           | `ClusterIP`                         |
| `database.service.port`        | Database service port                           | `5432`                              |
| `database.env.POSTGRES_DB`     | PostgreSQL database name                        | `todo_db`                           |
| `database.env.POSTGRES_USER`   | PostgreSQL user name                            | `todo_user`                         |
| `database.env.POSTGRES_PASSWORD` | PostgreSQL password                           | `todo_password`                     |
| `database.persistence.enabled` | Enable database persistence                     | `true`                              |
| `database.persistence.size`    | Database persistent volume size                 | `1Gi`                               |

## Using kubectl-ai and Kagent

Once the application is deployed, you can use kubectl-ai and Kagent for management:

```bash
# Deploy the todo frontend with 2 replicas
kubectl-ai "scale deployment/todo-chatbot-frontend --replicas=2"

# Scale the backend to handle more load
kubectl-ai "scale deployment/todo-chatbot-backend --replicas=3"

# Check why pods are failing
kubectl-ai "describe pods -l app=backend"

# Analyze cluster health
kagent "analyze the cluster health"

# Optimize resource allocation
kagent "optimize resource allocation"
```

## Uninstallation

To uninstall/delete the deployment:

```bash
helm delete todo-chatbot
```

## Docker AI Agent (Gordon) Commands

To build and push the Docker images using Gordon:

```bash
# Build backend image
docker ai "Build the Docker image for the backend service in the ./backend directory"

# Build frontend image
docker ai "Build the Docker image for the frontend service in the ./frontend directory"

# Push images to registry
docker ai "Push the todo-backend and todo-frontend images to Docker Hub"
```