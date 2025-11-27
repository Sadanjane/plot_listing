#!/bin/bash

# Script to update GitHub username in all Kubernetes deployment files
# Usage: ./update-github-username.sh YOUR_GITHUB_USERNAME

if [ -z "$1" ]; then
    echo "Error: GitHub username not provided"
    echo "Usage: ./update-github-username.sh YOUR_GITHUB_USERNAME"
    exit 1
fi

GITHUB_USERNAME=$1

echo "Updating GitHub username to: $GITHUB_USERNAME"

# Update all deployment files
files=(
    "k8s/listing-deployment.yaml"
    "k8s/inquiry-deployment.yaml"
    "k8s/analytics-deployment.yaml"
    "k8s/frontend-deployment.yaml"
)

for file in "${files[@]}"; do
    if [ -f "$file" ]; then
        # Use sed to replace YOUR_GITHUB_USERNAME with actual username
        if [[ "$OSTYPE" == "darwin"* ]]; then
            # macOS
            sed -i '' "s/YOUR_GITHUB_USERNAME/$GITHUB_USERNAME/g" "$file"
        else
            # Linux
            sed -i "s/YOUR_GITHUB_USERNAME/$GITHUB_USERNAME/g" "$file"
        fi
        echo "✓ Updated $file"
    else
        echo "✗ File not found: $file"
    fi
done

echo ""
echo "Done! All files updated with GitHub username: $GITHUB_USERNAME"
echo "Please verify the changes before committing."

