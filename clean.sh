#!/bin/bash
set -e

echo "=== Disk usage BEFORE ==="
df -h /

echo "=== Cleaning Docker (containers, dangling images, build cache) ==="
docker container prune -f
docker image prune -f
docker builder prune -af
# Note: intentionally NOT using --volumes so mysql_data is never deleted

echo "=== Cleaning unused k3s/containerd images ==="
sudo k3s crictl rmi --prune

echo "=== Cleaning Ubuntu apt cache & old logs (keeping last 3 days) ==="
sudo apt-get autoremove -y
sudo apt-get clean
sudo journalctl --vacuum-time=3d

echo "=== Disk usage AFTER ==="
df -h /