# Free Santa video generator in a container: ComfyUI + the two node packs, pinned by manifest.json.
# Models are NOT in the image (about 40 GB): they live in a mounted folder and are downloaded on first start.
# The NVIDIA driver comes from the host (NVIDIA Container Toolkit); CUDA libraries come with the torch wheels.
FROM python:3.13-slim-trixie

# Same torch build as the tested setup (see TESTING.md). Change them together, or not at all.
ARG TORCH_VERSION=2.14.1
ARG TORCHVISION_VERSION=0.29.1
ARG TORCHAUDIO_VERSION=2.11.0
ARG TORCH_INDEX=https://download.pytorch.org/whl/cu130
# Files written to the mounted folders belong to this user; set it to your own id if it is not 1000.
ARG UID=1000
ARG GID=1000

ENV PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PATH=/opt/venv/bin:$PATH NVIDIA_DRIVER_CAPABILITIES=compute,utility

RUN apt-get update \
 && apt-get install -y --no-install-recommends git ffmpeg libgl1 libglib2.0-0 \
 && rm -rf /var/lib/apt/lists/* \
 && groupadd -g ${GID} comfy && useradd -m -u ${UID} -g ${GID} comfy \
 && mkdir /opt/venv /opt/ComfyUI /opt/freesanta && chown comfy:comfy /opt/venv /opt/ComfyUI /opt/freesanta

USER comfy
RUN python -m venv /opt/venv \
 && printf 'torch==%s\ntorchvision==%s\ntorchaudio==%s\n' "$TORCH_VERSION" "$TORCHVISION_VERSION" "$TORCHAUDIO_VERSION" > /opt/constraints.txt \
 && pip install --index-url "$TORCH_INDEX" -c /opt/constraints.txt torch torchvision torchaudio

# ComfyUI at the version manifest.json says was tested.
COPY --chown=comfy:comfy manifest.json /opt/freesanta/manifest.json
RUN V=$(python -c "import json;print(json.load(open('/opt/freesanta/manifest.json'))['tested_with']['comfyui'])") \
 && git clone --depth 1 --branch "$V" https://github.com/comfyanonymous/ComfyUI /opt/ComfyUI \
 && pip install -c /opt/constraints.txt -r /opt/ComfyUI/requirements.txt

# The two node packs at their pinned commits (setup.py), then their full requirements.
# torch stays as installed above (constraints), so a node cannot swap it for another build.
COPY --chown=comfy:comfy scripts /opt/freesanta/scripts
COPY --chown=comfy:comfy workflows /opt/freesanta/workflows
RUN python /opt/freesanta/scripts/setup.py --comfyui /opt/ComfyUI --skip-models \
 && for r in /opt/ComfyUI/custom_nodes/*/requirements.txt; do pip install -c /opt/constraints.txt -r "$r"; done

COPY --chown=comfy:comfy docker/entrypoint.sh /opt/freesanta/entrypoint.sh
EXPOSE 8188
VOLUME ["/opt/ComfyUI/models", "/opt/ComfyUI/output"]
ENTRYPOINT ["sh", "/opt/freesanta/entrypoint.sh"]
