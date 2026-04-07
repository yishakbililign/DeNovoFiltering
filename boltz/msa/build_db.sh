#!/bin/bash

mkdir -p db
mkdir -p tmp

# Pull MMseqs2 Docker container if not present
IMAGE="ghcr.io/soedinglab/mmseqs2:latest"
if ! docker image inspect "$IMAGE" > /dev/null 2>&1; then
    echo "Image not found locally. Pulling..."
    docker pull "$IMAGE"
else
    echo "Image already exists locally. Skipping pull."
fi

# Download UniRef100 & create database
cd db
wget https://ftp.uniprot.org/pub/databases/uniprot/uniref/uniref100/uniref100.fasta.gz
gunzip uniref100.fasta.gz
cd ..

docker run --rm \
    -v $(pwd)/db:/db \
    -v $(pwd)/tmp:/tmp \
    ghcr.io/soedinglab/mmseqs2:latest \
    createdb /db/uniref100.fasta /db/uniref100

# Create search index for database
docker run --rm \
    -v $(pwd)/db:/db \
    -v $(pwd)/tmp:/tmp \
    ghcr.io/soedinglab/mmseqs2:latest \
    createindex /db/uniref100 /tmp