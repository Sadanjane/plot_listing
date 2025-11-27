# Plot Listing Microservices Application

A microservices-based plot listing application built with Flask, PostgreSQL, and Kubernetes, using GitHub Actions for CI/CD.

## 🏗️ Architecture

- **Frontend**: Static HTML/CSS/JS served via Nginx
- **Listing Service**: Flask API for managing plot listings (Port 5001)
- **Inquiry Service**: Flask API for handling customer inquiries (Port 5002)
- **Analytics Service**: Flask API for tracking events with PostHog (Port 5003)
- **PostgreSQL**: Database for storing all application data (Port 5432)

## 🚀 Quick Start

### **Start Here - Single Guide for Everything!**

**👉 Read [`DEPLOYMENT_GUIDE.md`](DEPLOYMENT_GUIDE.md)** - Complete step-by-step guide for AWS EKS deployment

This is the **only guide you need** - it covers everything from GitHub setup to AWS deployment with cost-optimized resources.

### Essential First Steps

**Follow the complete guide: [`DEPLOYMENT_GUIDE.md`](DEPLOYMENT_GUIDE.md)**

Quick overview:
1. Update GitHub username: `./update-github-username.sh YOUR_USERNAME`
2. Push to GitHub and wait for GitHub Actions
3. Create AWS EKS cluster (cost-optimized)
4. Deploy to AWS EKS
5. Access your application via LoadBalancer

**See [`DEPLOYMENT_GUIDE.md`](DEPLOYMENT_GUIDE.md) for detailed step-by-step instructions.**

## 📁 Project Structure

```
plot_listing/
├── frontend/              # Frontend static files
│   ├── index.html
│   ├── assets/
│   └── Dockerfile
├── listing-service/       # Listing API service
│   ├── app.py
│   ├── requirements.txt
│   └── Dockerfile
├── inquiry-service/       # Inquiry API service
│   ├── app.py
│   ├── requirements.txt
│   └── Dockerfile
├── analytics-service/     # Analytics API service
│   ├── app.py
│   ├── requirements.txt
│   └── Dockerfile
├── k8s/                   # Kubernetes manifests
│   ├── namespace.yaml
│   ├── postgres-deployment.yaml
│   ├── listing-deployment.yaml
│   ├── inquiry-deployment.yaml
│   ├── analytics-deployment.yaml
│   └── frontend-deployment.yaml
├── db/                    # Database schema
│   └── schema.sql
└── .github/
    └── workflows/
        └── docker-build.yml  # GitHub Actions CI/CD
```

## 📚 Documentation

- **`DEPLOYMENT_GUIDE.md`** - **⭐ Complete deployment guide (AWS EKS)** - **START HERE!**
- **`instructions.md`** - Original project notes

## 🔧 Prerequisites

- **AWS Account** (free tier eligible)
- **AWS CLI** installed and configured
- **eksctl** installed (EKS CLI tool)
- **kubectl** installed
- **Git** installed
- **GitHub account** with repository
- **PostHog account** (for analytics)

**All installation instructions are in [`DEPLOYMENT_GUIDE.md`](DEPLOYMENT_GUIDE.md)**

## 🛠️ Development

### Local Development

```bash
# Run PostgreSQL
docker run -d --name postgres \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=postgres \
  -e POSTGRES_DB=plot_listing \
  -p 5432:5432 \
  postgres:15

# Run services locally
cd listing-service && python app.py
cd inquiry-service && python app.py
cd analytics-service && python app.py
```

### Building Docker Images Locally

```bash
docker build -t listing-service:local ./listing-service
docker build -t inquiry-service:local ./inquiry-service
docker build -t analytics-service:local ./analytics-service
docker build -t plot-frontend:local ./frontend
```

## 🚢 Deployment

**👉 Follow [`DEPLOYMENT_GUIDE.md`](DEPLOYMENT_GUIDE.md) for complete AWS EKS deployment instructions.**

The guide covers:
- GitHub setup and image building
- AWS EKS cluster creation (cost-optimized)
- Complete deployment process
- Accessing your application
- Troubleshooting

## 🔐 Secrets Management

All sensitive data is stored in Kubernetes secrets:

```bash
# Create PostgreSQL secret
kubectl create secret generic postgres-secret \
  --from-literal=POSTGRES_PASSWORD='your-password' \
  -n plot-listing

# Create PostHog secret
kubectl create secret generic posthog-secret \
  --from-literal=POSTHOG_API_KEY='your-key' \
  -n plot-listing
```

## 📊 API Endpoints

### Listing Service (Port 5001)
- `GET /health` - Health check
- `GET /listings` - Get all listings
- `POST /listings` - Create new listing

### Inquiry Service (Port 5002)
- `GET /health` - Health check
- `POST /inquiries` - Create new inquiry
- `GET /inquiries` - Get all inquiries

### Analytics Service (Port 5003)
- `POST /track` - Track analytics event
- `GET /events` - Get all tracked events

## 🧪 Testing

```bash
# Port forward services
kubectl port-forward svc/listing-service 5001:5001 -n plot-listing
kubectl port-forward svc/inquiry-service 5002:5002 -n plot-listing
kubectl port-forward svc/analytics-service 5003:5003 -n plot-listing
kubectl port-forward svc/plot-frontend-service 8080:80 -n plot-listing

# Test endpoints
curl http://localhost:5001/health
curl http://localhost:5002/health
curl http://localhost:5003/events
```

## 🐛 Troubleshooting

See [`DEPLOYMENT_GUIDE.md`](DEPLOYMENT_GUIDE.md) for detailed troubleshooting steps.

Common issues:
- **ImagePullBackOff**: Check image name and package visibility
- **CrashLoopBackOff**: Check pod logs and database connection
- **LoadBalancer Pending**: Wait 5-10 minutes for AWS to provision
- **Connection refused**: Verify services are running and ports are correct

## 📝 License

This project is for educational purposes (CMM707 Coursework).

## 👤 Author

Created for CMM707 Semester 3 REF DEF Coursework.

---

**Need help?** Check [`DEPLOYMENT_GUIDE.md`](DEPLOYMENT_GUIDE.md) - it has everything you need including troubleshooting!

