lisitng service docker test

docker build -t listing-service:1.0 .
docker run -p 5001:5001 --name listing-service listing-service:1.0

docker network create plot-net
docker run -d \
  --name postgres \
  --network plot-net \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=postgres \
  -e POSTGRES_DB=plot_listing \
  -p 5432:5432 \
  postgres:15

docker run -p 5001:5001 \
  --name listing-service \
  --network plot-net \
  listing-service:1.0

Errors I got
Failed to pull image "listing-service:1.0": Error response from daemon: pull access denied for listing-service, repository does not exist or may require 'docker login': denied: requested access to the resource is denied


docker run -p 5002:5002 \
  --name inquiry-service \
  --network plot-net \
  inquiry-service:1.0

docker run -p 5003:5003 \
-e POSTHOG_API_KEY=phc_IRbnYKgUxXkfX1hzETheFtcmJ2nvR0A2yZrMgpNNbZT \
--network plot-net \
analytics-service:1.0


aws ecr get-login-password --region ap-southeast-1 | docker login --username AWS --password-stdin 524363213695.dkr.ecr.ap-southeast-1.amazonaws.com


kubectl create secret generic postgres-secret \
  --from-literal=POSTGRES_PASSWORD='malshan123!' \
  -n plot-listing

phc_IRbnYKgUxXkfX1hzETheFtcmJ2nvR0A2yZrMgpNNbZT - POSTHOG API KEY

kubectl create secret generic posthog-secret \
  --from-literal=POSTHOG_API_KEY='phc_IRbnYKgUxXkfX1hzETheFtcmJ2nvR0A2yZrMgpNNbZT' \
  -n plot-listing

## GitHub Container Registry (GHCR) Setup

### GitHub Actions Workflow
The project uses GitHub Actions to automatically build and push Docker images to GitHub Container Registry (GHCR).

**Workflow Location:** `.github/workflows/docker-build.yml`

**What it does:**
- Automatically builds all 4 Docker images (frontend, listing-service, inquiry-service, analytics-service) on push to main branch
- Pushes images to `ghcr.io/<your-username>/<image-name>`
- Creates tags: `latest`, branch name, and semantic version tags (if you push git tags)

**To use:**
1. The workflow uses `GITHUB_TOKEN` automatically (no setup needed)
2. Images are pushed to: `ghcr.io/<repository-owner>/<image-name>`
3. Update Kubernetes deployment files: Replace `YOUR_GITHUB_USERNAME` with your actual GitHub username/organization

### Pulling Images from GHCR

To pull images locally:
```bash
# Login to GHCR (use a Personal Access Token with `read:packages` permission)
echo $GITHUB_TOKEN | docker login ghcr.io -u YOUR_GITHUB_USERNAME --password-stdin

# Pull images
docker pull ghcr.io/YOUR_GITHUB_USERNAME/listing-service:latest
docker pull ghcr.io/YOUR_GITHUB_USERNAME/inquiry-service:latest
docker pull ghcr.io/YOUR_GITHUB_USERNAME/analytics-service:latest
docker pull ghcr.io/YOUR_GITHUB_USERNAME/plot-frontend:latest
```

### Kubernetes Image Pull Secret (if images are private)

If your GHCR images are private, create a pull secret:
```bash
kubectl create secret docker-registry ghcr-secret \
  --docker-server=ghcr.io \
  --docker-username=YOUR_GITHUB_USERNAME \
  --docker-password=YOUR_GITHUB_TOKEN \
  -n plot-listing
```

Then add to your deployment spec:
```yaml
spec:
  imagePullSecrets:
    - name: ghcr-secret
  containers:
    - name: ...
```

### Old ECR Commands (for reference)
```bash
# OLD: ECR login
aws ecr get-login-password --region ap-southeast-1 | docker login --username AWS --password-stdin 524363213695.dkr.ecr.ap-southeast-1.amazonaws.com
```

