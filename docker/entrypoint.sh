#!/bin/sh
# Container start: fetch missing models (skips files that exist), install the workflow, start ComfyUI.
set -eu

if [ "${SKIP_MODEL_DOWNLOAD:-0}" != "1" ]; then
  python /opt/freesanta/scripts/setup.py --comfyui /opt/ComfyUI
else
  mkdir -p /opt/ComfyUI/user/default/workflows
  cp /opt/freesanta/workflows/santa-generator.json /opt/ComfyUI/user/default/workflows/free-santa-generator.json
fi

# COMFY_ARGS is split on purpose, e.g. COMFY_ARGS="--lowvram"
# shellcheck disable=SC2086
exec python /opt/ComfyUI/main.py --listen 0.0.0.0 --port 8188 ${COMFY_ARGS:-}
