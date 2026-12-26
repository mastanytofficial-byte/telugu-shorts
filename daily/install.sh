#!/bin/bash
set -euo pipefail
sudo apt-get update -qq -o Acquire::Retries=3
sudo apt-get install -y -qq --no-install-recommends ffmpeg fonts-noto-core fonts-dejavu-core python3-venv
/usr/bin/python3 -m venv .venv
.venv/bin/python -m pip install -q --disable-pip-version-check --only-binary=:all: numpy==2.2.6 Pillow==12.2.0 onnxruntime==1.22.1 tokenizers==0.21.4
.venv/bin/python -c 'from PIL import features; assert features.check("raqm")'
.venv/bin/python daily/vision.py
