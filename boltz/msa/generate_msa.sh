#!/bin/bash

mkdir -p tmp
mkdir -p output

# Pull MMseqs2 Docker container if not present
IMAGE="ghcr.io/soedinglab/mmseqs2:latest"
if ! docker image inspect "$IMAGE" > /dev/null 2>&1; then
    echo "Image not found locally. Pulling..."
    docker pull "$IMAGE"
else
    echo "Image already exists locally. Skipping pull."
fi

# Create database for query
if [ ! -f "query/query.fasta" ]; then
    echo "Error: query/query.fasta not found - add fasta of search queries."
    exit 1
fi
docker run --rm \
    -v $(pwd)/query:/query \
    -v $(pwd)/tmp:/tmp \
    ghcr.io/soedinglab/mmseqs2:latest \
    createdb /query/query.fasta /query/querydb

# Run search of queries on UniRef100 database
if [ ! -f "db/uniref100" ]; then
    echo "Error: db/uniref100 not found - create UniRef100 database to run search."
    exit 1
fi
docker run --rm \
    -v $(pwd):/work \
    ghcr.io/soedinglab/mmseqs2:latest \
    search /work/query/querydb /work/db/uniref100 /work/results /work/tmp

# Build MSAs and extract to a3m files
docker run --rm \
    -v $(pwd):/work \
    ghcr.io/soedinglab/mmseqs2:latest \
    result2msa /work/query/querydb /work/db/uniref100 /work/results /work/msa \
    --msa-format-mode 5

docker run --rm \
    -v $(pwd):/work \
    ghcr.io/soedinglab/mmseqs2:latest \
    unpackdb /work/msa /work/output/
