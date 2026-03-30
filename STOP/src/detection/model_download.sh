#!/usr/bin/env bash
# Download YOLOv8 model weights
pip install ultralytics
python3 -c "from ultralytics import YOLO; YOLO('yolov8n.pt')"
echo 'Model downloaded.'
