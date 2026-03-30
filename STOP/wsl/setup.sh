#!/usr/bin/env bash
# setup.sh — Autonomous Video Intelligence WSL2 GPU bootstrap
set -euo pipefail

echo "[setup] Installing CUDA toolkit and NVIDIA drivers for WSL2..."
sudo apt-get update -qq
sudo apt-get install -y --no-install-recommends \
    cuda-toolkit-12-3 nvidia-cuda-toolkit \
    python3.11 python3.11-venv python3-pip \
    nodejs npm git curl wget build-essential

echo "[setup] Installing PyTorch with CUDA support..."
python3.11 -m venv /opt/avi-venv
source /opt/avi-venv/bin/activate
pip install --upgrade pip
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
pip install ultralytics fastapi uvicorn asyncpg redis kafka-python prometheus-client

echo "[setup] Setting GPU environment variables..."
cat >> ~/.bashrc << 'EOF'
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
export TORCH_CUDA_ARCH_LIST="8.0;8.6;8.9;9.0;12.0"
export CUDA_VISIBLE_DEVICES=0
source /opt/avi-venv/bin/activate
EOF

echo "[setup] WSL2 GPU environment ready."
