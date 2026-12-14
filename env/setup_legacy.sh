#!/usr/bin/env bash
set -euo pipefail
ENV_PREFIX=${1:?usage: setup_legacy.sh <env prefix> [repo dir]}
REPO_DIR=${2:-./FoodSeg103-Benchmark-v1}
P="$ENV_PREFIX/bin/pip"

"$P" install --no-deps timm==0.4.12
"$P" install --no-deps mmcv-full==1.3.0 -f https://download.openmmlab.com/mmcv/dist/cu111/torch1.8.0/index.html

if [ ! -d "$REPO_DIR" ]; then
  git clone https://github.com/LARC-CMU-SMU/FoodSeg103-Benchmark-v1.git "$REPO_DIR"
  git -C "$REPO_DIR" checkout 65e9fd6ff7bca7df23dc421216cd77a4259c22eb
fi

SW="$REPO_DIR/mmseg/models/backbones/swin_transformer.py"
if [ ! -f "$SW" ]; then
  curl -sfL https://raw.githubusercontent.com/SwinTransformer/Swin-Transformer-Semantic-Segmentation/87e6f90577435c94f3e92c7db1d36edc234d91f6/mmseg/models/backbones/swin_transformer.py -o "$SW"
  sed -i 's/^from mmcv_custom import load_checkpoint/from mmcv.runner import load_checkpoint/' "$SW"
  echo "from .swin_transformer import SwinTransformer" >> "$REPO_DIR/mmseg/models/backbones/__init__.py"
fi
UB="$REPO_DIR/configs/_base_/models/upernet_swin.py"
if [ ! -f "$UB" ]; then
  curl -sfL https://raw.githubusercontent.com/SwinTransformer/Swin-Transformer-Semantic-Segmentation/87e6f90577435c94f3e92c7db1d36edc234d91f6/configs/_base_/models/upernet_swin.py -o "$UB"
fi
echo "Legacy environment ready. On GPUs newer than those supported by the mmcv 1.3.0 CUDA ops (e.g. A100),"
echo "notebook 18 replaces the criss-cross attention op of CCNet with its pure-PyTorch implementation."
