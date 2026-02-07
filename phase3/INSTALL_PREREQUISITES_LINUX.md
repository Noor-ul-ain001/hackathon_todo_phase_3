# Installing Prerequisites on Linux

This guide will help you install all required tools for deploying the Todo Chatbot on Kubernetes using Minikube.

## Required Tools

1. Docker
2. kubectl
3. Minikube
4. Helm

## Installation Steps

### 1. Install Docker

```bash
# Update package index
sudo apt-get update

# Install prerequisites
sudo apt-get install -y \
    ca-certificates \
    curl \
    gnupg \
    lsb-release

# Add Docker's official GPG key
sudo mkdir -p /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg

# Set up the repository
echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu \
  $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

# Install Docker Engine
sudo apt-get update
sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin

# Add your user to the docker group (to run docker without sudo)
sudo usermod -aG docker $USER

# Apply the new group membership (or logout/login)
newgrp docker

# Verify installation
docker --version
docker run hello-world
```

### 2. Install kubectl

```bash
# Download the latest release
curl -LO "https://dl.k8s.io/release/$(curl -L -s https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl"

# Validate the binary (optional)
curl -LO "https://dl.k8s.io/release/$(curl -L -s https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl.sha256"
echo "$(cat kubectl.sha256)  kubectl" | sha256sum --check

# Install kubectl
sudo install -o root -g root -m 0755 kubectl /usr/local/bin/kubectl

# Verify installation
kubectl version --client
```

### 3. Install Minikube

```bash
# Download Minikube
curl -LO https://storage.googleapis.com/minikube/releases/latest/minikube-linux-amd64

# Install Minikube
sudo install minikube-linux-amd64 /usr/local/bin/minikube

# Clean up
rm minikube-linux-amd64

# Verify installation
minikube version
```

### 4. Install Helm

```bash
# Download the installation script
curl https://raw.githubusercontent.com/helm/helm/main/scripts/get-helm-3 | bash

# Verify installation
helm version
```

## Alternative: One-Line Installation Script

You can also use this automated script:

```bash
#!/bin/bash

echo "🔧 Installing Kubernetes development tools..."

# Install Docker
echo "📦 Installing Docker..."
sudo apt-get update
sudo apt-get install -y ca-certificates curl gnupg lsb-release
sudo mkdir -p /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg
echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu \
  $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
sudo apt-get update
sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
sudo usermod -aG docker $USER

# Install kubectl
echo "📦 Installing kubectl..."
curl -LO "https://dl.k8s.io/release/$(curl -L -s https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl"
sudo install -o root -g root -m 0755 kubectl /usr/local/bin/kubectl
rm kubectl

# Install Minikube
echo "📦 Installing Minikube..."
curl -LO https://storage.googleapis.com/minikube/releases/latest/minikube-linux-amd64
sudo install minikube-linux-amd64 /usr/local/bin/minikube
rm minikube-linux-amd64

# Install Helm
echo "📦 Installing Helm..."
curl https://raw.githubusercontent.com/helm/helm/main/scripts/get-helm-3 | bash

echo "✅ Installation complete!"
echo ""
echo "Verify installations:"
echo "  docker --version"
echo "  kubectl version --client"
echo "  minikube version"
echo "  helm version"
echo ""
echo "⚠️  IMPORTANT: You may need to logout and login again for Docker group changes to take effect"
echo "    Or run: newgrp docker"
```

Save this as `install-tools.sh` and run:

```bash
chmod +x install-tools.sh
./install-tools.sh
```

## Post-Installation

### 1. Verify Docker

```bash
# Check Docker version
docker --version

# Test Docker
docker run hello-world

# If you get permission denied, logout and login again, or run:
newgrp docker
```

### 2. Verify kubectl

```bash
kubectl version --client
```

Expected output:
```
Client Version: v1.28.x
```

### 3. Verify Minikube

```bash
minikube version
```

Expected output:
```
minikube version: v1.32.0
```

### 4. Verify Helm

```bash
helm version
```

Expected output:
```
version.BuildInfo{Version:"v3.13.x", ...}
```

## System Requirements

- **OS**: Ubuntu 20.04+ (or compatible Linux distribution)
- **RAM**: 8GB minimum (16GB recommended)
- **CPU**: 2+ cores (4+ recommended)
- **Disk**: 20GB free space
- **Virtualization**: Must be enabled in BIOS

### Check Virtualization Support

```bash
# Check if virtualization is enabled
egrep -c '(vmx|svm)' /proc/cpuinfo
```

If the output is greater than 0, virtualization is enabled. If not, enable it in your BIOS.

## Common Issues

### Docker Permission Denied

If you get "permission denied" when running docker commands:

```bash
# Add user to docker group
sudo usermod -aG docker $USER

# Apply changes (or logout/login)
newgrp docker

# Test
docker run hello-world
```

### Minikube Driver Issues

Minikube needs a driver. Docker is recommended:

```bash
# Set Docker as the default driver
minikube config set driver docker

# Or specify driver when starting
minikube start --driver=docker
```

### VirtualBox Alternative (if Docker driver doesn't work)

```bash
# Install VirtualBox
sudo apt-get install -y virtualbox virtualbox-ext-pack

# Use VirtualBox driver
minikube start --driver=virtualbox
```

## Next Steps

After installing all prerequisites, you can proceed with the deployment:

```bash
# 1. Start Minikube
minikube start --cpus=4 --memory=8192

# 2. Run the deployment script
cd /path/to/todo/phase3
chmod +x deploy.sh
./deploy.sh
```

## Troubleshooting

### Minikube Won't Start

```bash
# Delete existing cluster and start fresh
minikube delete
minikube start --cpus=4 --memory=8192

# Check logs
minikube logs
```

### Low Resources

If you have limited resources:

```bash
# Start with minimal resources
minikube start --cpus=2 --memory=4096
```

### Check Minikube Status

```bash
minikube status
```

Expected output:
```
minikube
type: Control Plane
host: Running
kubelet: Running
apiserver: Running
kubeconfig: Configured
```

## Optional: kubectl-ai and kagent

These are optional AI tools mentioned in the deployment guide:

### kubectl-ai

```bash
# Install krew (kubectl plugin manager)
(
  set -x; cd "$(mktemp -d)" &&
  OS="$(uname | tr '[:upper:]' '[:lower:]')" &&
  ARCH="$(uname -m | sed -e 's/x86_64/amd64/' -e 's/\(arm\)\(64\)\?.*/\1\2/' -e 's/aarch64$/arm64/')" &&
  KREW="krew-${OS}_${ARCH}" &&
  curl -fsSLO "https://github.com/kubernetes-sigs/krew/releases/latest/download/${KREW}.tar.gz" &&
  tar zxvf "${KREW}.tar.gz" &&
  ./"${KREW}" install krew
)

# Add to PATH
echo 'export PATH="${KREW_ROOT:-$HOME/.krew}/bin:$PATH"' >> ~/.bashrc
source ~/.bashrc

# Install kubectl-ai
kubectl krew install ai
```

## Resources

- [Docker Documentation](https://docs.docker.com/engine/install/ubuntu/)
- [kubectl Installation](https://kubernetes.io/docs/tasks/tools/install-kubectl-linux/)
- [Minikube Documentation](https://minikube.sigs.k8s.io/docs/start/)
- [Helm Documentation](https://helm.sh/docs/intro/install/)

---

**Ready?** Once all tools are installed, proceed to [DEPLOYMENT.md](DEPLOYMENT.md) or [KUBERNETES_QUICKSTART.md](KUBERNETES_QUICKSTART.md) for deployment instructions.
