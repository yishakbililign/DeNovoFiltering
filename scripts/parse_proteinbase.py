import pandas as pd
import numpy as np
import json
import argparse
from urllib.request import urlopen
from urllib.error import URLError, HTTPError
import shutil
import os
from collections import Counter

def extract_metrics(evaluations: list[dict], metrics: list[str], target: str = None) -> dict:
    """
    Extract specific metrics from a list of dictionaries.

    Parameters:
    -----------
    evaluations : list[dict]
        Entry data for a binder design from Proteinbase database.

    metrics : list[str]
        Specific metrics to extract from `evaluations`.

    target : str
        Name of binder target to use for extracting binding assay results. Default is None.

    Returns:
    --------
    extracted : dict
        Dictionary containing results for all selected metrics (keys).
    """

    extracted = {}
    extracted["kd"] = [] # Collect all measurements for averaging

    if not target:
        target_entries = []
        for entry in evaluations:
            if "target" in entry and entry["target"] is not None:
                target_entries.append(entry["target"])

        if target_entries:
            counts = Counter(target_entries)
            target = counts.most_common(1)[0][0]
        else:
            target = None

    extracted["target"] = target

    for entry in evaluations:
        if entry["metric"] in metrics:
            if isinstance(entry["value"], dict):
                extracted[entry["metric"]] = entry["value"].get("url", None)
            elif entry["metric"] == "kd":
                if entry["target"] == target:
                    extracted["kd"].append(float(entry["value"]))
            elif (entry["metric"] == "binding") or (entry["metric"] == "binding_strength"):
                if (entry["target"] == target):
                    extracted[entry["metric"]] = entry["value"]
            else:
                extracted[entry["metric"]] = entry["value"] 
    if extracted["kd"]:
        extracted["kd"] = np.mean(extracted["kd"]) # average measurements
    else:
        extracted["kd"] = None

    return extracted

def download_url(url: str, output_path: str):
    """
    Download a URL to an output path.

    Parameters:
    -----------
    url : str
        URL to download from.

    output_path : str
        Output path to save download to.
    """

    if pd.isna(url) or pd.isna(output_path):
        return 0
    try:
        with urlopen(url) as response, open(output_path, "wb") as output:
            shutil.copyfileobj(response, output)
    except HTTPError as e:
        print(f"HTTP Error: {e.code}")
    except URLError as e:
        print(f"URL Error: {e.reason}")

def format_data(df: pd.DataFrame, metrics: list[str], target: str = None) -> pd.DataFrame:
    """
    Re-format a dataframe with columns for specified metrics parsed from JSON-formatted column.

    Parameters:
    -----------
    df : pd.DataFrame
        Dataframe to reformat with an "evaluations" column to parse.

    metrics : list[str]
        Specific metrics to extract from "evaluations" column in `df` and create new columns from.

    target : str
        Name of binder target. Default is None.
    
    Returns:
    --------
    formatted_df : pd.DataFrame
       Re-formatted dataframe with new `metrics` columns added.
    """

    df["evaluations"] = df["evaluations"].apply(json.loads)

    df_metrics = (
        df["evaluations"]
        .apply(lambda x: extract_metrics(x, metrics, target))
        .apply(pd.Series)
        .reindex(columns=metrics + ["target"])
    )
    df.drop(columns='evaluations', inplace=True)

    formatted_df = pd.concat([df, df_metrics], axis=1)
    return formatted_df

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Parse & reformat Proteinbase collections")
    parser.add_argument('-i', '--input', type=str, required=True, help="Input csv path")
    parser.add_argument('-o', '--output', type=str, required=True, help="Output csv path")
    parser.add_argument('-t', '--target', type=str, default=None, help="Binder target (Optional)")
    parser.add_argument('-d', '--download', type=str, help="Directory to download structures (Optional)")

    args = parser.parse_args()
 
    df = pd.read_csv(args.input)
    if not "evaluations" in df.columns:
        raise KeyError("Expected column 'evaluations' is missing from input csv")
    
    # Metrics to extract from Proteinbase collection
    selected_metrics = [
        "design_class", "classification", "expressed", "expression-yield",
        "molecular_weight", "binding_strength", "binding", "kd",
        "boltz2_plddt", "boltz2_pdockq", "boltz2_pdockq2", 
        "boltz2_min_ipsae", "boltz2_ptm", "boltz2_iptm", "boltz2_lis",
        "boltz2_complex_iplddt", "boltz2_complex_pde", "boltz2_structure_prediction",
        "esmfold_plddt", "esmfold_structure_prediction", 
        "proteinmpnn_score", "redesigned_proteinmpnn_score", "proteinmpnn_seq_recovery" 
    ]

    formatted_df = format_data(df, selected_metrics, args.target)
    formatted_df.to_csv(args.output, index=False)

    if args.download:
        os.makedirs(args.download, exist_ok=True)

        # Download all Boltz2 structure predictions
        formatted_df.apply(
            lambda x: download_url(
                x['boltz2_structure_prediction'], 
                os.path.join(args.download, x['id'] + '_boltz2.cif')
            ), axis=1
        )

        # Download all ESMFold structure predictions
        formatted_df.apply(
            lambda x: download_url(
                x['esmfold_structure_prediction'], 
                os.path.join(args.download, x['id'] + '_esmfold.cif')
            ), axis=1
        )
