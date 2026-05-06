# Boltz Prediction Pipeline

Pipeline for generating structure predictions using [**Boltz2**](https://github.com/jwohlwend/boltz). Full results for the Boltz2 predictions used in this project can be accessed [here](https://zenodo.org/records/20044025).

## Directory Map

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
    ├── nipah_boltz_comparison.ipynb
    ├── nipah_boltz2_replicates.csv
    └── run_boltz.sh   
```

## Configuration

The Boltz2 structure prediction pipeline uses a Docker container which can be built from `boltz/Dockerfile` with the following command:

```bash
cd boltz
docker build -t boltz-image .
```

## Usage

### Reproducability Analysis

`nipah_boltz2_replicates.csv` contains confidence metric outputs from triplicate runs for binder designs from the [Adaptyv Bio Nipah Competition](https://proteinbase.com/collections/nipah-binder-competition-results). Replicate results are compared to those from the Proteinbase collection in `nipah_boltz_comparison.ipynb`.

### Boltz2 Structure Prediction

```bash
usage: run_boltz.sh <config_file> <output_dir> [gpu]  
```

`boltz/run_boltz.sh` will run a Boltz2 prediction for a configuration `yaml` file and output the results to `output_dir`. Can optionally run on a GPU, if available, by specifiying the device. Requires `boltz-image` Docker container to be built (see: [Configuration](#configuration)). Example configuration files can be found in `boltz/config/` with respective outputs in `boltz/results/` (see: [Boltz](#boltz)).

MSAs for the targets used in this project are available in `boltz/msa/output`, generated using [MMSeqs2](https://github.com/soedinglab/mmseqs2) with the [UniRef100 database](https://www.uniprot.org/uniref). These can be reproduced by first creating the search database using `build_db.sh` (**WARNING: Creating this database locally requires over 2TB of disk space**) followed by `generate_msa.sh`. Both require Docker to pull and run MMSeqs2 through the `ghcr.io/soedinglab/mmseqs2:latest` container.
