# 🚀 Complete Deployment Guide - Plot Listing Application (AWS EKS)

**Single comprehensive guide for deploying to AWS EKS with cost-optimized resources.**

---

## 📋 Table of Contents

1. [Overview](#overview)
2. [Prerequisites](#prerequisites)
3. [Step 1: Update GitHub Username](#step-1-update-github-username)
4. [Step 2: Push to GitHub](#step-2-push-to-github)
5. [Step 3: Set Up AWS EKS Cluster](#step-3-set-up-aws-eks-cluster)
6. [Step 4: Configure kubectl](#step-4-configure-kubectl)
7. [Step 5: Deploy to AWS EKS](#step-5-deploy-to-aws-eks)
8. [Step 6: Access Your Application](#step-6-access-your-application)
9. [Troubleshooting](#troubleshooting)
10. [Cost Optimization Tips](#cost-optimization-tips)

---

## 🎯 Overview

This guide will help you deploy the Plot Listing microservices application to **AWS EKS (Elastic Kubernetes Service)** using **cost-optimized resources**.

### Application Components:
- **Frontend** - Nginx serving static files (Port 80)
- **Listing Service** - Flask API (Port 5001)
- **Inquiry Service** - Flask API (Port 5002)
- **Analytics Service** - Flask API (Port 5003)
- **PostgreSQL** - Database (Port 5432)

### Estimated Monthly Cost:
- **EKS Cluster**: ~$0.10/hour = ~$73/month (cluster management)
- **EC2 Nodes**: ~$15-30/month (2x t3.small spot instances)
- **EBS Storage**: ~$1/month (10GB)
- **Load Balancer**: ~$16/month (if using ALB)
- **Total**: ~$105-120/month (can be reduced with spot instances)

---

## ✅ Prerequisites

Before starting, ensure you have:

1. ✅ **AWS Account** (free tier eligible)
2. ✅ **AWS CLI** installed and configured
3. ✅ **eksctl** installed (EKS CLI tool)
4. ✅ **kubectl** installed
5. ✅ **Git** installed
6. ✅ **GitHub account** with repository created
7. ✅ **PostHog account** (for analytics) - Get API key from https://posthog.com

### Install Required Tools

#### Install AWS CLI
```bash
# macOS
brew install awscli

# Linux
curl "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o "awscliv2.zip"
unzip awscliv2.zip
sudo ./aws/install

# Verify
aws --version
```

#### Install eksctl
```bash
# macOS
brew install eksctl

# Linux
curl --silent --location "https://github.com/weaveworks/eksctl/releases/latest/download/eksctl_$(uname -s)_amd64.tar.gz" | tar xz -C /tmp
sudo mv /tmp/eksctl /usr/local/bin

# Verify
eksctl version
```

#### Install kubectl
```bash
# macOS
brew install kubectl

# Linux
curl -LO "https://dl.k8s.io/release/$(curl -L -s https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl"
sudo install -o root -g root -m 0755 kubectl /usr/local/bin/kubectl

# Verify
kubectl version --client
```

#### Configure AWS CLI
```bash
aws configure
# Enter your:
# - AWS Access Key ID
# - AWS Secret Access Key
# - Default region (e.g., us-east-1)
# - Default output format (json)
```

---

## Step 1: Update GitHub Username

**CRITICAL**: You must update your GitHub username in all deployment files before pushing to GitHub.

### Option A: Using the Script (Easiest)
```bash
# Make script executable
chmod +x update-github-username.sh

# Run the script (replace with YOUR GitHub username)
./update-github-username.sh YOUR_GITHUB_USERNAME
```

### Option B: Manual Update
Replace `YOUR_GITHUB_USERNAME` in these 4 files:
- `k8s/listing-deployment.yaml`
- `k8s/inquiry-deployment.yaml`
- `k8s/analytics-deployment.yaml`
- `k8s/frontend-deployment.yaml`

**Example**: If your username is `john-doe`, change:
```yaml
image: ghcr.io/YOUR_GITHUB_USERNAME/listing-service:latest
```
to:
```yaml
image: ghcr.io/john-doe/listing-service:latest
```

---

## Step 2: Push to GitHub

### 2.1 Initialize Git (if not done)
```bash
cd /Users/sadanjanemalshan/plot_listing/plot_listing
git init
```

### 2.2 Add All Files
```bash
git add .
```

### 2.3 Create Initial Commit
```bash
git commit -m "Initial commit: Plot listing application for AWS EKS"
```

### 2.4 Add GitHub Remote
```bash
# Replace YOUR_USERNAME with your GitHub username
git remote add origin https://github.com/YOUR_USERNAME/plot_listing.git
```

### 2.5 Push to GitHub
```bash
git branch -M main
git push -u origin main
```

**If authentication fails:**
- Go to: GitHub → Settings → Developer settings → Personal access tokens
- Create token with `repo` scope
- Use token as password when pushing

### 2.6 Wait for GitHub Actions
1. Go to your GitHub repository
2. Click **"Actions"** tab
3. Wait for workflow to complete (5-10 minutes)
4. Verify all 4 images are built successfully

### 2.7 Make Packages Public
1. Go to GitHub repository → **"Packages"** section
2. Click each package:
   - `plot-frontend`
   - `listing-service`
   - `inquiry-service`
   - `analytics-service`
3. For each: **Package settings** → **Change visibility** → **Public**

---

## Step 3: Set Up AWS EKS Cluster

### 3.1 Create EKS Cluster with Cost-Optimized Settings

This creates a cluster with:
- **2 nodes** using **t3.small** instances (cheapest suitable size)
- **Spot instances** for 50% cost savings
- **Minimal resources** for development/testing

```bash
# Create cluster (takes 15-20 minutes)
eksctl create cluster \
  --name plot-listing-cluster \
  --region us-east-1 \
  --version 1.28 \
  --nodegroup-name standard-workers \
  --node-type t3.small \
  --nodes 2 \
  --nodes-min 1 \
  --nodes-max 3 \
  --managed \
  --spot \
  --spot-instance-types t3.small,t3.medium \
  --asg-access \
  --full-ecr-access \
  --alb-ingress-access
```

**What this does:**
- Creates EKS cluster named `plot-listing-cluster`
- Uses `us-east-1` region (cheapest)
- 2 worker nodes with `t3.small` instances
- Uses spot instances (up to 70% cheaper)
- Auto-scales between 1-3 nodes
- Grants necessary permissions

**Cost**: ~$15-30/month for nodes + $73/month for cluster = ~$88-103/month

### 3.2 Verify Cluster Creation
```bash
# Check cluster status
eksctl get cluster --name plot-listing-cluster --region us-east-1

# List node groups
eksctl get nodegroup --cluster plot-listing-cluster --region us-east-1
```

---

## Step 4: Configure kubectl

### 4.1 Update kubeconfig
```bash
aws eks update-kubeconfig --name plot-listing-cluster --region us-east-1
```

### 4.2 Verify Connection
```bash
# Check cluster info
kubectl cluster-info

# Verify nodes
kubectl get nodes

# Check current context
kubectl config current-context
```

**Expected output:**
- Cluster info should show EKS endpoint
- 2 nodes should be in "Ready" state
- Context should be `arn:aws:eks:us-east-1:ACCOUNT:cluster/plot-listing-cluster`

---

## Step 5: Deploy to AWS EKS

### 5.1 Create Namespace
```bash
kubectl apply -f k8s/namespace.yaml
```

### 5.2 Create Secrets

#### PostgreSQL Secret
```bash
kubectl create secret generic postgres-secret \
  --from-literal=POSTGRES_PASSWORD='your-secure-password-here' \
  -n plot-listing
```

**⚠️ Important**: Use a **strong password**! Example: `P@ssw0rd123!PlotListing`

#### PostHog Secret
```bash
kubectl create secret generic posthog-secret \
  --from-literal=POSTHOG_API_KEY='phc_IRbnYKgUxXkfX1hzETheFtcmJ2nvR0A2yZrMgpNNbZT' \
  -n plot-listing
```

**Replace with your actual PostHog API key if different!**

### 5.3 Update Storage Class for AWS

Edit `k8s/postgres-pvc.yaml` and ensure it has:
```yaml
storageClassName: gp2
```

Or uncomment the line if it's commented.

### 5.4 Deploy PostgreSQL with Persistent Storage
```bash
# Create PersistentVolumeClaim
kubectl apply -f k8s/postgres-pvc.yaml

# Deploy PostgreSQL
kubectl apply -f k8s/postgres-deployment.yaml

# Wait for PostgreSQL to be ready (2-3 minutes)
kubectl wait --for=condition=ready pod -l app=postgres -n plot-listing --timeout=300s
```

### 5.5 Initialize Database Schema (Optional)
```bash
# Get PostgreSQL pod name
POD_NAME=$(kubectl get pod -l app=postgres -n plot-listing -o jsonpath='{.items[0].metadata.name}')

# Copy schema file
kubectl cp db/schema.sql plot-listing/$POD_NAME:/tmp/schema.sql

# Execute schema
kubectl exec -it $POD_NAME -n plot-listing -- psql -U postgres -d plot_listing -f /tmp/schema.sql
```

### 5.6 Deploy All Services
```bash
# Deploy all services
kubectl apply -f k8s/listing-deployment.yaml
kubectl apply -f k8s/inquiry-deployment.yaml
kubectl apply -f k8s/analytics-deployment.yaml
kubectl apply -f k8s/frontend-deployment.yaml
```

### 5.7 Verify Deployment
```bash
# Check all pods (should all be Running)
kubectl get pods -n plot-listing

# Check all services
kubectl get svc -n plot-listing

# Check persistent volume
kubectl get pvc -n plot-listing
```

**Expected output:**
- All pods in `Running` state
- Frontend service should show `EXTERNAL-IP` (may take 5-10 minutes)
- PostgreSQL PVC should be `Bound`

---

## Step 6: Access Your Application

### 6.1 Get LoadBalancer External IP

The frontend service uses `LoadBalancer` type, which automatically creates an AWS Load Balancer:

```bash
# Get external IP (may take 5-10 minutes to provision)
kubectl get svc plot-frontend-service -n plot-listing

# Watch until EXTERNAL-IP appears
kubectl get svc plot-frontend-service -n plot-listing -w
```

**Example output:**
```
NAME                    TYPE           CLUSTER-IP      EXTERNAL-IP
plot-frontend-service   LoadBalancer   10.100.x.x      a1b2c3d4e5f6g7h8.us-east-1.elb.amazonaws.com
```

### 6.2 Access Frontend

Open in browser:
```
http://EXTERNAL-IP
```

Or if using the DNS name:
```
http://a1b2c3d4e5f6g7h8.us-east-1.elb.amazonaws.com
```

### 6.3 Access API Services (Optional)

For API access, you can:

**Option A: Port Forward (Temporary)**
```bash
# Listing service
kubectl port-forward svc/listing-service 5001:5001 -n plot-listing

# Then access: http://localhost:5001/health
```

**Option B: Use LoadBalancer (Create separate services)**
Modify service types to LoadBalancer if needed.

**Option C: Use Ingress (Recommended for production)**
See Ingress setup below.

---

## 🌐 Optional: Set Up Ingress with Domain

For production, use Ingress with a domain name:

### 6.4 Install AWS Load Balancer Controller

```bash
# Install AWS Load Balancer Controller
kubectl apply -k "https://github.com/aws/eks-charts/stable/aws-load-balancer-controller/crds?ref=master"

# Install using Helm (if you have Helm)
helm repo add eks https://aws.github.io/eks-charts
helm install aws-load-balancer-controller eks/aws-load-balancer-controller \
  -n kube-system \
  --set clusterName=plot-listing-cluster \
  --set serviceAccount.create=false \
  --set serviceAccount.name=aws-load-balancer-controller
```

### 6.5 Configure Ingress

Edit `k8s/ingress.yaml`:
1. Replace `yourdomain.com` with your actual domain
2. Uncomment the AWS ALB annotation
3. Update the ingress class

### 6.6 Deploy Ingress

```bash
kubectl apply -f k8s/ingress.yaml

# Get Ingress IP
kubectl get ingress -n plot-listing
```

### 6.7 Configure DNS

Point your domain to the Ingress IP:
- `yourdomain.com` → Frontend
- `api.yourdomain.com` → API services

---

## 🐛 Troubleshooting

### Issue: LoadBalancer Stuck in Pending

**Cause**: AWS is provisioning the load balancer (takes 5-10 minutes).

**Solutions**:
1. **Wait**: Load balancer provisioning takes time
2. **Check IAM permissions**: Ensure cluster has ELB permissions
3. **Check service events**:
   ```bash
   kubectl describe svc plot-frontend-service -n plot-listing
   ```

### Issue: Pods Can't Pull Images

**Cause**: Image pull authentication or network issues.

**Solutions**:
1. **Verify images are public** in GitHub Packages
2. **Check image name** is correct (GitHub username)
3. **Check pod events**:
   ```bash
   kubectl describe pod <pod-name> -n plot-listing
   ```

### Issue: PersistentVolumeClaim Stuck in Pending

**Cause**: Storage class not configured.

**Solutions**:
1. **Check storage classes**:
   ```bash
   kubectl get storageclass
   ```
2. **Verify `gp2` exists** (default for EKS)
3. **Check PVC details**:
   ```bash
   kubectl describe pvc postgres-pvc -n plot-listing
   ```

### Issue: Database Connection Errors

**Cause**: Services can't reach PostgreSQL.

**Solutions**:
1. **Verify PostgreSQL is running**:
   ```bash
   kubectl get pods -l app=postgres -n plot-listing
   ```
2. **Check service name** is `postgres` (not `postgres-service`)
3. **Check secrets**:
   ```bash
   kubectl get secrets -n plot-listing
   ```
4. **Check pod logs**:
   ```bash
   kubectl logs -l app=listing-service -n plot-listing
   ```

### Issue: Nodes Not Ready

**Cause**: Spot instances were terminated or cluster issues.

**Solutions**:
1. **Check node status**:
   ```bash
   kubectl get nodes
   kubectl describe node <node-name>
   ```
2. **Scale up nodes**:
   ```bash
   eksctl scale nodegroup standard-workers \
     --cluster plot-listing-cluster \
     --nodes 2 \
     --region us-east-1
   ```

---

## 💰 Cost Optimization Tips

### Current Setup (Already Optimized)
- ✅ Using `t3.small` instances (cheapest suitable)
- ✅ Using spot instances (up to 70% savings)
- ✅ Auto-scaling (1-3 nodes)
- ✅ Minimal storage (10GB)

### Additional Cost Savings

1. **Stop Cluster When Not in Use**
   ```bash
   # Scale down to 0 nodes (saves node costs)
   eksctl scale nodegroup standard-workers \
     --cluster plot-listing-cluster \
     --nodes 0 \
     --region us-east-1
   
   # Scale back up when needed
   eksctl scale nodegroup standard-workers \
     --cluster plot-listing-cluster \
     --nodes 2 \
     --region us-east-1
   ```

2. **Use Smaller Instance Types** (if resources allow)
   - `t3.micro` or `t3.nano` for very light workloads
   - Note: May cause performance issues

3. **Reduce Storage**
   - Change PVC size from 10Gi to 5Gi if not needed

4. **Delete Load Balancer When Not Needed**
   - Load balancer costs ~$16/month
   - Use port-forwarding for development

5. **Use AWS Free Tier**
   - First 12 months: Some EC2 instances free
   - Check AWS Free Tier eligibility

### Estimated Monthly Costs

| Resource | Cost |
|----------|------|
| EKS Cluster | $73/month |
| EC2 Nodes (2x t3.small spot) | $15-30/month |
| EBS Storage (10GB) | $1/month |
| Load Balancer | $16/month (optional) |
| **Total** | **$105-120/month** |

**With optimizations** (no LB, scale down when not in use): **~$88-103/month**

---

## ✅ Verification Checklist

Before considering deployment complete:

- [ ] GitHub username updated in all 4 deployment files
- [ ] Code pushed to GitHub
- [ ] GitHub Actions workflow completed
- [ ] All packages public in GitHub Packages
- [ ] AWS CLI configured
- [ ] eksctl installed
- [ ] kubectl configured
- [ ] EKS cluster created
- [ ] kubectl connected to cluster
- [ ] Namespace created
- [ ] Secrets created (postgres-secret, posthog-secret)
- [ ] Storage class configured (gp2)
- [ ] PostgreSQL PVC bound
- [ ] All pods running
- [ ] Frontend LoadBalancer has external IP
- [ ] Can access frontend in browser
- [ ] API endpoints responding
- [ ] Database connection working

---

## 🧹 Cleanup (When Done)

To avoid ongoing costs, delete resources:

```bash
# Delete all deployments
kubectl delete namespace plot-listing

# Delete EKS cluster (this deletes everything)
eksctl delete cluster --name plot-listing-cluster --region us-east-1
```

**Warning**: This permanently deletes all data and resources!

---

## 📚 Quick Reference Commands

```bash
# View all resources
kubectl get all -n plot-listing

# View pod logs
kubectl logs -l app=listing-service -n plot-listing -f

# Restart a deployment
kubectl rollout restart deployment/listing-service -n plot-listing

# Scale deployment
kubectl scale deployment listing-service --replicas=2 -n plot-listing

# Get service external IP
kubectl get svc plot-frontend-service -n plot-listing

# Port forward for testing
kubectl port-forward svc/listing-service 5001:5001 -n plot-listing
```

---

## 🎓 Next Steps

After deployment:

1. **Test the Application**
   - Create listings via API
   - Submit inquiries
   - Check analytics events

2. **Monitor Costs**
   - Check AWS Cost Explorer
   - Set up billing alerts

3. **Set Up Backups**
   - Configure PostgreSQL backups
   - Use AWS RDS for production (optional)

4. **Improve Security**
   - Use stronger passwords
   - Set up network policies
   - Enable encryption

5. **Scale as Needed**
   - Increase replicas for high traffic
   - Add more nodes for performance

---

**Your application is now deployed to AWS EKS! 🎉**

For questions or issues, check the troubleshooting section above.

