# Minikube Installation Summary

## ✅ What Has Been Completed

I have successfully installed Minikube for you! Here's what was done:

### 1. Installed Minikube v1.37.0
- Downloaded the Windows version of Minikube
- Installed it to `~/bin/minikube.exe`
- Added to your PATH in `~/.bashrc`

### 2. Verified Prerequisites
- ✅ Docker Desktop is installed and running
- ✅ Helm is installed
- ✅ kubectl v1.35.0 is installed

### 3. Started Minikube Cluster
Minikube is currently starting with the following configuration:
- **Driver**: Docker
- **Container Runtime**: containerd (switched from docker due to cri-dockerd issues)
- **CPUs**: 2
- **Memory**: 3072MB (3GB)

## 🎯 Current Status

Minikube is in the process of starting. The cluster initialization takes 2-5 minutes depending on your system.

## 📋 Next Steps

### 1. Wait for Minikube to Finish Starting

Open a new terminal and check the status:

```bash
~/bin/minikube.exe status
```

Expected output when ready:
```
minikube
type: Control Plane
host: Running
kubelet: Running
apiserver: Running
kubeconfig: Configured
```

### 2. If Minikube is Still Starting

Wait a few more minutes and check again. You can monitor the progress:

```bash
~/bin/minikube.exe logs | tail -50
```

### 3. If There Are Issues

If after 10 minutes the cluster isn't starting, try this:

```bash
# Delete the current cluster
~/bin/minikube.exe delete

# Increase Docker Desktop memory allocation:
# 1. Open Docker Desktop
# 2. Go to Settings → Resources
# 3. Increase Memory to at least 6GB
# 4. Click "Apply & Restart"

# Then start Minikube again
~/bin/minikube.exe start --cpus=2 --memory=4096 --driver=docker --container-runtime=containerd
```

### 4. Once Minikube is Running

Verify kubectl can connect:

```bash
kubectl get nodes
```

Expected output:
```
NAME       STATUS   ROLES           AGE   VERSION
minikube   Ready    control-plane   1m    v1.34.0
```

### 5. Deploy the Todo Chatbot

Once Minikube is fully running, deploy the application:

```bash
# Make the script executable
chmod +x deploy.sh

# Run the deployment
./deploy.sh
```

## 🔧 Using Minikube

### Essential Commands

```bash
# Check status
~/bin/minikube.exe status

# Stop the cluster (keeps data)
~/bin/minikube.exe stop

# Start the cluster again
~/bin/minikube.exe start

# Delete the cluster (removes all data)
~/bin/minikube.exe delete

# Get Minikube IP
~/bin/minikube.exe ip

# Open Kubernetes dashboard
~/bin/minikube.exe dashboard

# SSH into the Minikube VM
~/bin/minikube.exe ssh

# View logs
~/bin/minikube.exe logs
```

### Access Services

After deploying the Todo Chatbot:

```bash
# Get the Minikube IP
MINIKUBE_IP=$(~/bin/minikube.exe ip)

# Access the application
Frontend: http://$MINIKUBE_IP:30300
Backend: http://$MINIKUBE_IP:30800
```

## 💡 Tips

### Add Minikube to PATH Permanently

Add this to your shell configuration file (`~/.bashrc` or `~/.bash_profile`):

```bash
export PATH="$HOME/bin:$PATH"
```

Then you can use `minikube` instead of `~/bin/minikube.exe`.

### Increase Docker Desktop Resources

For better performance:
1. Open Docker Desktop
2. Go to Settings → Resources
3. Set:
   - CPUs: 4
   - Memory: 6-8 GB
   - Disk: 40 GB
4. Click "Apply & Restart"

Then restart Minikube:

```bash
~/bin/minikube.exe delete
~/bin/minikube.exe start --cpus=4 --memory=6144 --driver=docker --container-runtime=containerd
```

## 🐛 Troubleshooting

### Issue: "command not found: minikube"

**Solution**: Use the full path or reload your shell:

```bash
source ~/.bashrc
# OR
~/bin/minikube.exe status
```

### Issue: "Requested memory allocation XXXMB is more than your system limit"

**Solution**: Increase Docker Desktop memory or reduce Minikube memory:

```bash
~/bin/minikube.exe start --cpus=2 --memory=2048
```

### Issue: Cluster won't start after 10 minutes

**Solution 1**: Delete and recreate with different settings:

```bash
~/bin/minikube.exe delete
~/bin/minikube.exe start --cpus=2 --memory=3072 --driver=docker
```

**Solution 2**: Try different driver (requires VirtualBox):

```bash
# Install VirtualBox first
~/bin/minikube.exe start --driver=virtualbox
```

### Issue: kubectl can't connect

**Solution**: Update the kubeconfig:

```bash
~/bin/minikube.exe update-context
kubectl config use-context minikube
```

### Issue: Pods can't pull images

**Solution**: Configure Docker environment to use Minikube's daemon:

```bash
# In Git Bash or WSL
eval $(~/bin/minikube.exe docker-env)

# Then rebuild images
docker build -t todo-backend:latest ./backend
docker build -t todo-frontend:latest ./frontend
docker build -t todo-mcp-server:latest ./mcp-server
```

## 📚 Additional Resources

- [Minikube Documentation](https://minikube.sigs.k8s.io/docs/)
- [Docker Desktop Documentation](https://docs.docker.com/desktop/windows/)
- [kubectl Cheat Sheet](https://kubernetes.io/docs/reference/kubectl/cheatsheet/)

## 📁 Files Created

- **Installation Script**: `install-tools.sh`
- **Deployment Guide**: `DEPLOYMENT.md`
- **Quick Start**: `KUBERNETES_QUICKSTART.md`
- **Deployment Summary**: `DEPLOYMENT_SUMMARY.md`
- **Prerequisites Guide**: `INSTALL_PREREQUISITES_LINUX.md`
- **This File**: `MINIKUBE_INSTALLATION_SUMMARY.md`

## ✅ Ready to Deploy

Once Minikube shows all components as "Running", you're ready to deploy the Todo Chatbot:

```bash
./deploy.sh
```

The script will:
1. Configure Docker to use Minikube's daemon
2. Build all Docker images
3. Deploy using Helm
4. Display access URLs

---

**Current Installation Status**: ✅ Minikube installed and starting

**Next Action**: Wait for Minikube to finish starting, then run `./deploy.sh`
