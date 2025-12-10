#!/bin/bash
# deploy.sh

set -e

# Configuration
NAMESPACE="production"
SERVICE_NAME="mcp-server"
NEW_VERSION="v1.2.3"
IMAGE="mcp-server:$NEW_VERSION"

echo "Starting blue-green deployment..."

# Step 1: Pull latest image
docker pull $IMAGE

# Step 2: Deploy green (new version)
kubectl set image deployment/mcp-server-green \
  mcp-server=$IMAGE \
  -n $NAMESPACE

# Step 3: Wait for green to be ready
kubectl rollout status deployment/mcp-server-green \
  -n $NAMESPACE \
  --timeout=5m

# Step 4: Run health checks on green
echo "Running health checks on green..."
GREEN_POD=$(kubectl get pod -l deployment=mcp-server-green -n $NAMESPACE -o jsonpath='{.items[0].metadata.name}')
kubectl exec $GREEN_POD -n $NAMESPACE -- curl -f http://localhost:8000/health

# Step 5: Switch traffic from blue to green
kubectl patch service $SERVICE_NAME \
  -n $NAMESPACE \
  -p '{"spec":{"selector":{"deployment":"mcp-server-green"}}}'

echo "Switched traffic to green deployment"

# Step 6: Monitor for issues (5 minutes)
sleep 300

# Step 7: If successful, update blue and mark as primary
kubectl set image deployment/mcp-server-blue \
  mcp-server=$IMAGE \
  -n $NAMESPACE

echo "Blue-green deployment complete"
