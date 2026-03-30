#!/usr/bin/env bash
# gpu-check.sh — Validates CUDA, nvidia-smi, and PyTorch GPU availability
set -euo pipefail

echo "=== GPU Health Check — Autonomous Video Intelligence ==="

echo "[1/4] nvidia-smi..."
nvidia-smi --query-gpu=name,memory.total,memory.free,utilization.gpu \
           --format=csv,noheader,nounits

echo "[2/4] CUDA version..."
nvcc --version 2>/dev/null || echo "nvcc not found — using runtime CUDA"
python3 -c "import torch; print('CUDA available:', torch.cuda.is_available()); \
            print('Device:', torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'None')"

echo "[3/4] PyTorch GPU tensor test..."
python3 -c "
import torch
if torch.cuda.is_available():
    x = torch.rand(1000, 1000, device='cuda')
    y = torch.mm(x, x)
    print('GPU tensor multiply: OK — shape', y.shape)
else:
    print('WARNING: CUDA not available')
"

echo "[4/4] Memory pool check..."
python3 -c "
import torch
if torch.cuda.is_available():
    print('Allocated:', round(torch.cuda.memory_allocated()/1e9, 2), 'GB')
    print('Reserved: ', round(torch.cuda.memory_reserved()/1e9, 2), 'GB')
"

echo "=== GPU check complete ==="
