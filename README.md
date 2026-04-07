# BIOVIA-1-26

## Overview

Final repository for MSSE Capstone project group BIOVIA-1-26.

This project aims to analyze and refine **filtering strategies for *de novo* protein binders** using confidence metrics & structural features of deep learning structure predictions.  

This repository uses open-source *de novo* design datasets from [**Proteinbase**](https://proteinbase.com/). 

## Repository Map

```
root/
├── boltz/
├── data/
├── figures/
├── notebooks/
├── scripts/
├── utils/
├── data/
├── environment.yml
└── README.md
```

### Data

Datasets & protein structures used for statistical analysis & modeling.

```
root/
└── data/
    ├── processed/
    |   ├── nipah/
    |       ├── nipah_binder_dataset.csv
    |       └── nipah_binder_structural_features.csv
    |   └── full/
    |       ├── full_binder_dataset.csv
    |       └── full_binder_structural_features.csv
    ├── structures/
    |   ├── nipah/
    |       ├── <id>_boltz2.cif
    |       └── <id>_esmfold.cif
    |   └── full/
    |       ├── <id>_boltz2.cif
    |       └── <id>_esmfold.cif
    ├── proteinbase_collection_full_28_01_2026.csv
    ├── proteinbase_collection_nipah-binder-competition-results.csv
    └── target_sequences.csv
```

### Notebooks

Notebooks used for EDA, statistical analysis, plotting, etc.

```
root/
└── notebooks/
```

### Scripts

Python scripts with CLI for data processing & feature extraction.

```
root/
└── scripts/
    ├── analyze_structure.py
    ├── parse_proteinbase.py
    └── read_boltz.py
```

### Boltz

Pipeline for generating structure predictions using [**Boltz2**](https://github.com/jwohlwend/boltz). 

```
root/
└── boltz/
    ├── config/ # Input configuration files
    |   └── config_<id>.yaml     
    ├── msa/ # Target MSA generation
    |   ├── output/
    |       └── <target>_msa.a3m
    |   ├── query/
    |       └── query.fasta
    |   ├── build_db.sh
    |   └── generate_msa.sh
    ├── results/ # Boltz2 prediction results
    |   ├── boltz_results_config_<id>
    |       ├── predictions / config-<id>
    |           ├── confidence_config_<id>_model_0.json
    |           ├── config_<id>_model_0.cif
    |           └── ...
    |       └── ...
    |   └── ...
    ├── Dockerfile
    └── run_boltz.sh   
```

## Configuration

Create a `conda` environment with all required package dependencies for Python scripts in this repository with the following command:

```bash
conda env create -f environment.yml -n <env_name>
```

The Boltz2 structure prediction pipeline uses a Docker container which can be built from `boltz/Dockerfile` with the following command:

```bash
cd boltz
docker build -t boltz-image .
```

## Usage



### Parsing Proteinbase Datasets

```bash
usage: parse_proteinbase.py [-h] --input FILE --output FILE [--target NAME] [--download DIR]
```

| Flag | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `-i`, `--input` | str | ✅ | — | Input csv path |
| `-o`, `--output` | str | ✅ | — | Output csv path |
| `-t`, `--target` | str | ❌ | `None` | Binder target |
| `-d`, `--download` | str | ❌ | — | Directory to download structures |

`scripts/parse_proteinbase.py` can be used to parse the Nipah competition dataset from Proteinbase saved in `data/proteinbase_collection_nipah-binder-competition-results.csv` to produce a new csv in `data/processed/nipah/nipah_binder_dataset.csv` with the following command: 

```bash
python scripts/parse_proteinbase.py -i data/proteinbase_collection_nipah-binder-competition-results.csv -o data/processed/nipah/nipah_binder_dataset.csv -t nipah-glycoprotein-g
```

The full Proteinbase collection saved in `data/proteinbase_collection_full_28_01_2026.csv` can similarly be processed to produce a new csv in `data/processed/full/full_binder_dataset.csv` with the following command:

```bash
python scripts/parse_proteinbase.py -i data/proteinbase_collection_full_28_01_2026.csv -o data/processed/full/full_binder_dataset.csv
```

### Extracting Structural Features

```
usage: analyze_structures.py [-h] --input DIR --output FILE [--source NAME] [--target TARGET_CHAIN_ID] [--binder BINDER_CHAIN_ID]
```

| Flag | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `-i`, `--input` | str | ✅ | — | Input directory of CIF files |
| `-o`, `--output` | str | ✅ | — | Output csv path |
| `-s`, `--source` | str | ❌ | `boltz2` | Structure prediction source |
| `-t`, `--target` | str | ❌ | `A` | Chain id of target |
| `-b`, `--binder` | str | ❌ | `B` | Chain id of binder |

`scripts/analyze_structure.py` can be used to extract features from bound structures in CIF files. Files should be named in the format `<id>_<source>.cif` where `id` is a unique identifier for the binder submission. This can be used to extract features from the Nipah competition Boltz structure predictions in `data/structures/nipah/` with the following command:

```bash
python scripts/analyze_structures.py -i data/structures/nipah/ -o data/processed/nipah/nipah_structural_features.csv
```

### Boltz2 Structure Prediction

```bash
usage: run_boltz.sh <config_file> <output_dir> [gpu]  
```

`boltz/run_boltz.sh` will run a Boltz2 prediction for a configuration `yaml` file and output the results to `output_dir`. Can optionally run on a GPU, if available, by specifiying the device. Requires `boltz-image` Docker container to be built (see: [Configuration](#configuration)). Example configuration files can be found in `boltz/config/` with respective outputs in `boltz/results/` (see: [Boltz](#boltz)).

MSAs for the targets used in this project are available in `boltz/msa/output`, generated using [MMSeqs2](https://github.com/soedinglab/mmseqs2) with the [UniRef100 database](https://www.uniprot.org/uniref). These can be reproduced by first creating the search database using `build_db.sh` (**WARNING: Creating this database locally requires over 2TB of disk space**) followed by `generate_msa.sh`. Both require Docker to pull and run MMSeqs2 through the `ghcr.io/soedinglab/mmseqs2:latest` container.

### Compiling Boltz2 Prediction Results

```bash
usage: read_boltz.py [-h] --input DIR --output FILE [--copy DIR]
```

| Flag | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `-i`, `--input` | str | ✅ | — | Directory containing Boltz prediction output |
| `-o`, `--output` | str | ✅ | — | Output path for compiled CSV |
| `-c`, `--copy` | str | ❌ | — | Directory to copy output CIF files |

`scripts/read_boltz.py` can be used to compile & calculate confidence metrics for Boltz2 predictions. This uses code from the [Adaptyv Bio Nipah competition](https://github.com/adaptyvbio/nipah_ipsae_pipeline) for calculating ipSAE & LIS (see: `utils/ipsae.py`). Example results can be compiled to `data/processed/full/full_binder_confidence_metrics.csv` with the structures copied to `data/structures/full/` using the following command:

```bash
python scripts/read_boltz.py -i boltz/results -o data/processed/full/full_binder_confidence_metrics.csv -c data/structures/full/
```