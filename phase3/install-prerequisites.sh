#!/bin/bash
# Bash script to install prerequisites for Todo Chatbot deployment on Minikube

set -e  # Exit on error

echo "🚀 Installing Prerequisites for Todo Chatbot Deployment..."
echo ""

# Function to check if a command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# 1. Install Strimzi Kafka Operator
echo "📦 Step 1: Installing Strimzi Kafka Operator..."

# Create kafka namespace
kubectl create namespace kafka --dry-run=client -o yaml | kubectl apply -f -

# Install Strimzi operator
kubectl create -f 'https://strimzi.io/install/latest?namespace=kafka' -n kafka

echo "✅ Strimzi Kafka Operator installed"
echo ""

# Wait for operator to be ready
echo "⏳ Waiting for Strimzi operator to be ready..."
kubectl wait --for=condition=Ready pod -l name=strimzi-cluster-operator -n kafka --timeout=300s

echo "✅ Strimzi operator is ready"
echo ""

# 2. Deploy Kafka Cluster
echo "📦 Step 2: Deploying Kafka Cluster..."
kubectl apply -f kafka-cluster.yaml -n kafka

echo "⏳ Waiting for Kafka cluster to be ready (this may take several minutes)..."
kubectl wait kafka/todo-kafka-cluster --for=condition=Ready --timeout=600s -n kafka

echo "✅ Kafka cluster deployed and ready"
echo ""

# 3. Create Kafka Topics
echo "📦 Step 3: Creating Kafka Topics..."
kubectl apply -f kafka-topics.yaml -n kafka

sleep 5

echo "✅ Kafka topics created"
echo ""

# 4. Install Dapr
echo "📦 Step 4: Installing Dapr on Kubernetes..."

# Check if Dapr CLI is installed
if ! command_exists dapr; then
    echo "⚠️  Dapr CLI not found. Installing Dapr CLI..."

    # Install Dapr CLI
    wget -q https://raw.githubusercontent.com/dapr/cli/master/install/install.sh -O - | /bin/bash

    echo "✅ Dapr CLI installed"
else
    echo "✅ Dapr CLI already installed"
fi

# Initialize Dapr on Kubernetes
echo "⏳ Installing Dapr runtime on Kubernetes..."
dapr init --kubernetes --wait

echo "✅ Dapr installed on Kubernetes"
echo ""

# Verify Dapr installation
echo "🔍 Verifying Dapr installation..."
kubectl get pods -n dapr-system

echo ""
echo "✅ All prerequisites installed successfully!"
echo ""
echo "📋 Summary:"
echo "  - Strimzi Kafka Operator: Installed in 'kafka' namespace"
echo "  - Kafka Cluster: Running in 'kafka' namespace"
echo "  - Kafka Topics: task-events, reminders, task-updates, audit-log"
echo "  - Dapr: Installed in 'dapr-system' namespace"
echo ""
echo "🎯 Next Steps:"
echo "  1. Run ./deploy.sh to deploy the Todo Chatbot application"
echo ""
