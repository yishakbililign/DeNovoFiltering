#!/bin/bash

config="$1"
output="$2"
gpu="${3:-}"

IMAGE="boltz-image"

if ! docker image inspect "$IMAGE" > /dev/null 2>&1; then
    echo "Error: Docker image '$IMAGE' not found locally."
    echo "Build it first with: docker build -t $IMAGE ."
    exit 1
fi

if [ -z "$config" ] || [ -z "$output" ]; then
    echo "Usage: $0 <config> <output> [gpu]"
    exit 1
fi

DOCKER_ARGS = "--rm --shm-size=16g -v $(pwd):/work"

if [ -n "$gpu" ] && docker info | grep -q "Runtimes:.*nvidia"; then
    DOCKER_ARGS="$DOCKER_ARGS --gpus device=$gpu -e CUDA_VISIBLE_DEVICES=$gpu"
else
    echo "Running on CPU"
fi

docker run $DOCKER_ARGS \
    $IMAGE "/work/$config" \
    --out_dir "/work/$output" \
    --write_full_pae