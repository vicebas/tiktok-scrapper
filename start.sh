#!/bin/bash

# Usage: ./deploy_droplet.sh <DROPLET_USER> <DROPLET_IP>
# Example: ./deploy_droplet.sh root 123.45.67.89

DROPLET_USER="$1"
DROPLET_IP="$2"
PROJECT_DIR="$(pwd)"
REMOTE_DIR="/home/$DROPLET_USER/tiktok-scrapper"

if [ -z "$DROPLET_USER" ] || [ -z "$DROPLET_IP" ]; then
  echo "Usage: $0 <DROPLET_USER> <DROPLET_IP>"
  exit 1
fi

echo "Uploading project to droplet..."
scp -r "$PROJECT_DIR" "$DROPLET_USER@$DROPLET_IP:/home/$DROPLET_USER/"

echo "Connecting to droplet and setting up Docker..."
ssh "$DROPLET_USER@$DROPLET_IP" << EOF
  cd "$REMOTE_DIR"
  sudo apt update
  sudo apt install -y docker.io
  sudo systemctl start docker
  sudo systemctl enable docker
  echo "Building Docker image..."
  sudo docker build -t tiktok-scrapper .
  echo "Running Docker container..."
  sudo docker run --rm -it --ipc=host tiktok-scrapper
EOF