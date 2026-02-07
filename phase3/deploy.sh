#!/bin/bash

# Deployment script for Todo Intelligence Platform with Kafka and Dapr on Minikube

set -e  # Exit on any error

echo "🚀 Deploying Todo Intelligence Platform with Kafka and Dapr..."
echo ""

# ========================================
# Check Prerequisites
# ========================================
echo "📋 Checking prerequisites..."

for cmd in minikube kubectl helm dapr; do
    if ! command -v $cmd &> /dev/null; then
        echo "❌ $cmd is not installed"
        echo "Please install $cmd before running this script"
        exit 1
    fi
done

echo "✅ All prerequisites installed"
echo ""

# ========================================
# Start Minikube
# ========================================
if ! minikube status &> /dev/null; then
    echo "📍 Starting Minikube with recommended settings..."
    minikube start --cpus=6 --memory=12288 --disk-size=40g --driver=docker
    echo "✅ Minikube started successfully"
else
    echo "📍 Minikube is already running"
fi

# Enable metrics server
minikube addons enable metrics-server &> /dev/null || true

echo ""

# ========================================
# Install Kafka (Strimzi)
# ========================================
echo "📦 Installing Kafka with Strimzi operator..."

# Create kafka namespace
kubectl create namespace kafka --dry-run=client -o yaml | kubectl apply -f -

# Add Strimzi Helm repo
helm repo add strimzi https://strimzi.io/charts/ &> /dev/null || true
helm repo update &> /dev/null

# Install or upgrade Strimzi operator
if helm list -n kafka | grep -q strimzi-kafka-operator; then
    echo "Strimzi operator already installed, upgrading..."
    helm upgrade strimzi-kafka-operator strimzi/strimzi-kafka-operator \
        --namespace kafka \
        --set watchNamespaces="{default,kafka}" \
        --wait --timeout=5m
else
    echo "Installing Strimzi operator..."
    helm install strimzi-kafka-operator strimzi/strimzi-kafka-operator \
        --namespace kafka \
        --set watchNamespaces="{default,kafka}" \
        --wait --timeout=5m
fi

echo "✅ Strimzi operator ready"

# Apply Kafka cluster configuration
echo "Creating Kafka cluster..."
kubectl apply -f kafka-cluster.yaml -n kafka

# Apply Kafka topics
echo "Creating Kafka topics..."
kubectl apply -f kafka-topics.yaml -n kafka

# Create Kafka service in default namespace
kubectl apply -f kafka-service-default.yaml

# Wait for Kafka to be ready
echo "⏳ Waiting for Kafka cluster to be ready (this may take 3-5 minutes)..."
kubectl wait kafka/todo-kafka-cluster --for=condition=Ready --timeout=10m -n kafka

echo "✅ Kafka cluster ready!"
echo ""

# ========================================
# Install Dapr
# ========================================
echo "📦 Installing Dapr runtime..."

# Check if Dapr is already installed
if kubectl get namespace dapr-system &> /dev/null; then
    echo "Dapr already installed"
else
    echo "Installing Dapr..."
    dapr init --kubernetes --wait --timeout 600
fi

# Verify Dapr installation
dapr status -k

echo "✅ Dapr runtime ready!"
echo ""

# ========================================
# Build Docker Images
# ========================================
echo "📦 Building Docker images..."

# Set Docker environment to use Minikube's Docker daemon
eval $(minikube docker-env)

# Build backend image
echo "🏗️  Building backend image..."
docker build -t todo-backend:latest ./backend

# Build frontend image
echo "🏗️  Building frontend image..."
docker build -t todo-frontend:latest ./frontend

# Build MCP server image
echo "🏗️  Building MCP server image..."
docker build -t todo-mcp-server:latest ./mcp-server

# Build notification service image
echo "🏗️  Building notification service image..."
docker build -t todo-notification-service:latest ./notification-service

# Build audit service image
echo "🏗️  Building audit service image..."
docker build -t todo-audit-service:latest ./audit-service

echo "✅ All Docker images built successfully!"
echo ""

# ========================================
# Deploy Application with Helm
# ========================================
echo "🚢 Deploying application with Helm..."

# Get Minikube IP
MINIKUBE_IP=$(minikube ip)
echo "📍 Minikube IP: $MINIKUBE_IP"

# Navigate to Helm chart directory
cd helm/todo-chatbot

# Install or upgrade Helm release
if helm list | grep -q todo-chatbot; then
    echo "Upgrading existing installation..."
    helm upgrade todo-chatbot . \
        --set frontend.env.NEXT_PUBLIC_API_URL="http://${MINIKUBE_IP}:30800" \
        --wait --timeout=10m
else
    echo "Installing application..."
    helm install todo-chatbot . \
        --set frontend.env.NEXT_PUBLIC_API_URL="http://${MINIKUBE_IP}:30800" \
        --wait --timeout=10m
fi

# Return to project root
cd ../..

echo "✅ Application deployed successfully!"
echo ""

# ========================================
# Display Status and Access Information
# ========================================
echo "🎉 Deployment completed successfully!"
echo ""
echo "📊 Cluster Status:"
echo "═══════════════════════════════════════════════════════════════"
kubectl get pods
echo ""

echo "📋 Dapr Components:"
echo "═══════════════════════════════════════════════════════════════"
kubectl get components
echo ""

echo "🌐 Access URLs:"
echo "═══════════════════════════════════════════════════════════════"
echo "   Frontend:        http://${MINIKUBE_IP}:30300"
echo "   Backend API:     http://${MINIKUBE_IP}:30800"
echo "   API Docs:        http://${MINIKUBE_IP}:30800/docs"
echo ""

echo "📋 Useful Commands:"
echo "═══════════════════════════════════════════════════════════════"
echo "   View all pods:              kubectl get pods"
echo "   View Kafka pods:            kubectl get pods -n kafka"
echo "   View Dapr pods:             kubectl get pods -n dapr-system"
echo "   Backend logs:               kubectl logs -l app=backend -c todo-chatbot-backend"
echo "   Backend Dapr logs:          kubectl logs -l app=backend -c daprd"
echo "   Notification service logs:  kubectl logs -l app=notification -c notification"
echo "   Audit service logs:         kubectl logs -l app=audit -c audit"
echo "   Kafka topics:               kubectl get kafkatopic -n kafka"
echo "   Dapr components:            kubectl get components"
echo "   Dapr dashboard:             dapr dashboard -k"
echo ""

echo "🧪 Testing Event Flow:"
echo "═══════════════════════════════════════════════════════════════"
echo "1. Create a user and task via the API"
echo "2. Check backend logs for event publishing"
echo "3. Check notification service logs for event consumption"
echo "4. Check audit service logs for event logging"
echo "5. View events in Kafka:"
echo "   kubectl run kafka-consumer -n kafka --rm -it --restart=Never \\"
echo "     --image=quay.io/strimzi/kafka:0.38.0-kafka-3.6.0 -- \\"
echo "     bin/kafka-console-consumer.sh \\"
echo "       --bootstrap-server todo-kafka-cluster-kafka-bootstrap:9092 \\"
echo "       --topic task-events --from-beginning"
echo ""

echo "🛠️  Troubleshooting:"
echo "═══════════════════════════════════════════════════════════════"
echo "   If pods are pending:        kubectl describe pod <pod-name>"
echo "   If CrashLoopBackOff:        kubectl logs <pod-name>"
echo "   Check events:               kubectl get events --sort-by='.lastTimestamp'"
echo "   Restart deployment:         kubectl rollout restart deployment <name>"
echo ""

echo "✨ Event-Driven Architecture is now running!"
echo "   - Kafka: Message streaming"
echo "   - Dapr: Distributed runtime with pub/sub, state, and secrets"
echo "   - Backend: Publishing events to Kafka"
echo "   - Notification Service: Consuming task-events and reminders"
echo "   - Audit Service: Logging all events"
