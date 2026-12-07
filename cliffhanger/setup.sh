#!/bin/bash
# Prépare le programme qualité gratuit dans une nouvelle session
set -e
cd "$(dirname "$0")"
pip install --break-system-packages -q onnxruntime opencv-contrib-python-headless numpy >/dev/null 2>&1 || true
[ -f models/isnet-anime.onnx ] || curl -sL -o models/isnet-anime.onnx https://github.com/danielgatis/rembg/releases/download/v0.0.0/isnet-anime.onnx
pip install --break-system-packages -q kokoro-onnx soundfile >/dev/null 2>&1 || true
[ -f models/kokoro-v1.0.onnx ] || curl -sL -o models/kokoro-v1.0.onnx https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
[ -f models/voices-v1.0.bin ] || curl -sL -o models/voices-v1.0.bin https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
which ffmpeg >/dev/null || (apt-get install -y -q ffmpeg >/dev/null 2>&1 || true)
python3 -c "import onnxruntime,cv2;print('programme qualite pret')"
