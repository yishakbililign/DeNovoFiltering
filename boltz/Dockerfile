# CUDA 12 base image
FROM docker.io/nvidia/cuda:12.1.1-cudnn8-runtime-ubuntu22.04

ENV DEBIAN_FRONTEND=noninteractive
WORKDIR /workspace

# Install system dependencies
RUN apt-get update && apt-get install -y \
    git \
    wget \
    python3 \
    python3-pip \
    python3-dev \
    build-essential \
    sed \
    && rm -rf /var/lib/apt/lists/*

RUN python3 -m pip install --upgrade pip

# Install PyTorch stack
RUN pip install \
    ipywidgets \
    torch \
    torchvision \
    torchaudio

# Clone Boltz repo
RUN git clone https://github.com/jwohlwend/boltz.git

# Patch precision
RUN sed -i 's/bf16-mixed/32-true/g' boltz/src/boltz/main.py

# Patch weights_only line to fix PyTorch version conflicts
RUN sed -i '1325 s/^\([[:space:]]*\))/\1    weights_only=False,\n\1)/' boltz/src/boltz/main.py

# Install Python dependencies
RUN pip install \
    numpy \
    hydra-core \
    pytorch-lightning \
    pytorch_lightning \
    rdkit \
    dm-tree \
    requests \
    pandas \
    types-requests \
    einops \
    einx \
    fairscale \
    mashumaro \
    modelcif \
    wandb \
    click \
    pyyaml \
    biopython \
    scipy \
    numba \
    gemmi \
    py3Dmol \
    scikit-learn \
    chembl_structure_pipeline \
    cuequivariance_ops_cu12 \
    cuequivariance_ops_torch_cu12 \
    cuequivariance_torch

# Install Boltz
RUN cd boltz && pip install --no-deps -e .

# Pre-download CCD data and model checkpoints
RUN mkdir -p /root/.boltz

RUN wget -O /root/.boltz/mols.tar \
https://huggingface.co/boltz-community/boltz-2/resolve/main/mols.tar

RUN wget -O /root/.boltz/boltz2_conf.ckpt \
https://huggingface.co/boltz-community/boltz-2/resolve/main/boltz2_conf.ckpt

RUN wget -O /root/.boltz/boltz2_aff.ckpt \
https://huggingface.co/boltz-community/boltz-2/resolve/main/boltz2_aff.ckpt

RUN tar -xf /root/.boltz/mols.tar -C /root/.boltz

RUN ls -lh /root/.boltz

WORKDIR /workspace

# Entrypoint to run structure prediction
ENTRYPOINT ["boltz", "predict"]
CMD []
