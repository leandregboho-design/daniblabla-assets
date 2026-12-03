#!/bin/bash
# Prépare le programme qualité gratuit dans une nouvelle session
set -e
cd "$(dirname "$0")"
pip install --break-system-packages -q onnxruntime opencv-contrib-python-headless numpy >/dev/null 2>&1 || true
[ -f models/isnet-anime.onnx ] || curl -sL -o models/isnet-anime.onnx https://github.com/danielgatis/rembg/releases/download/v0.0.0/isnet-anime.onnx
which ffmpeg >/dev/null || (apt-get install -y -q ffmpeg >/dev/null 2>&1 || true)
python3 -c "import onnxruntime,cv2;print('programme qualite pret')"
