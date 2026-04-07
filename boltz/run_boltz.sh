#!/bin/bash

config="$1"
output="$2"
gpu="$3"

docker run --rm \
    --gpu \
    --shm-size=16g \
    -e CUDA_VISIBLE_DEVICES="$gpu"
    -v $(pwd):/work
    boltz-image "/work/$config" --out_dir "work/$output" --write_full_pae
