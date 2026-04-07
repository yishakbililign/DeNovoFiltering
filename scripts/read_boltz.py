import glob
import pandas as pd
import json
import os
import shutil
import warnings
import argparse
from utils.ipsae import ipsae

def map_results(results_dir: str) -> dict[str, str]:
    """
    Get paths to key output results files from Boltz prediction.

    Parameters:
    -----------
    results_dir : str
        Main output directory of Boltz prediction. 

    Returns:
    -----------     
    results_map : dict[str, str]
        Dictionary of paths to results files:

            - "binder_id" : Unique identifier of binder with results in `results_dir`.
            - "confidence" : Path to confidence JSON file. None if file is not found.
            - "pae" : Path to PAE npz file. None if file is not found.
            - "structure" : Path to predicted structure CIF file. None of file is not found. 
    """

    results_map = {}
    binder_id = os.path.basename(os.path.normpath(results_dir)).replace('boltz_results_config_', '')
    results_map['binder_id'] = binder_id

    predictions_dir = os.path.join(results_dir, f"predictions/config_{binder_id}")
    if not os.path.isdir(predictions_dir):
        warnings.warn(f"No predictions found for {binder_id} in {results_dir}.")
        return None
    
    confidence_file_path = os.path.join(predictions_dir, f"confidence_config_{binder_id}_model_0.json")
    if not os.path.isfile(confidence_file_path):
        warnings.warn(f"No confidence output found for {binder_id} in {predictions_dir}.")
        return None
    results_map['confidence'] = confidence_file_path

    pae_file_path = os.path.join(predictions_dir, f"pae_config_{binder_id}_model_0.npz")
    if not os.path.isfile(pae_file_path):
        warnings.warn(f"No PAE output found for {binder_id} in {predictions_dir}.")
        results_map['pae'] = None
    else:
        results_map['pae'] = pae_file_path
    
    structure_file_path = os.path.join(predictions_dir, f"config_{binder_id}_model_0.cif")
    if not os.path.isfile(structure_file_path):
        warnings.warn(f"No predicted structure file found for {binder_id} in {predictions_dir}.")
        results_map['structure'] = None
    else:
        results_map['structure'] = structure_file_path
    
    return results_map
    
def copy_structure(binder_id: str, structure_file_path: str, new_dir: str):
    """
    Copy structure CIF file to new location.

    Parameters:
    -----------
    binder_id : str
        Unique identifier of binder to be used in new filename: "<`binder_id`>_boltz2.cif". 

    structure_file_path : str
        Path to CIF file to be moved.

    new_dir : str
        Directory to copy structure file to.  
    """

    os.makedirs(new_dir, exist_ok=True)
    new_structure_path = os.path.join(new_dir, f"{binder_id}_boltz2.cif")

    if not os.path.exists(new_structure_path):
        shutil.copy(structure_file_path, new_structure_path)


def read_confidence(confidence_file_path: str) -> dict[str, float]: 
    """
    Read confidence metrics from JSON file.

    Parameters:
    -----------
    confidence_file_path : str
        Path to prediction confidence JSON file.
        
    Returns:
    --------
    filtered : dict[str, float]
        Dictionary containing selected confidence metrics.
    """

    metrics = [
        'ptm', 
        'iptm', 
        'complex_plddt', 
        'complex_iplddt',
        'complex_pde'
    ]
    with open(confidence_file_path, 'r') as f:
        data = json.load(f)
    
    filtered = {k: data.get(k) for k in metrics}
    return filtered
    
# Code from Adaptyv Bio Nipah competition: https://github.com/adaptyvbio/nipah_ipsae_pipeline 
def calculate_ipsae(
        pae_file_path: str, 
        structure_file_path: str, 
        pae_cutoff: float =15.0, 
        dist_cutoff: float =15.0
    ) -> dict:
    """
    Calculate ipSAE and related scores for protein-protein interactions.

    Parameters:
    -----------
    pae_file_path : str
        Path to the PAE file (JSON for AF2/AF3, NPZ for Boltz1).

    structure_file_path : str
        Path to the structure file (PDB for AF2, mmCIF for AF3/Boltz1).

    pae_cutoff : float
        Cutoff value for PAE in score calculations. Default is 15.0.

    dist_cutoff : float
        Cutoff value for distance in score calculations. Default is 15.0.

    Returns:
    --------
    results : dict
        Dictionary containing all calculated scores.
    """

    ipsae(pae_file_path, structure_file_path, pae_cutoff, dist_cutoff)

    df = pd.read_csv(structure_file_path.replace('.cif', f'_{int(pae_cutoff)}_{int(dist_cutoff)}.txt'))
    results = {}

    for i, row in df[df.Type=="max"].iterrows():
        chainpair = f"{row['Chn1']}-{row['Chn2']}"

        results[chainpair] = {
            "max": {
                **{col: row[col] for col in df.columns[5:-1]}
            }
        }
        mask = (df['Chn1'] == row['Chn1']) & (df['Chn2'] == row['Chn2']) & (df['Type'] != "max")
        min_vals = df[mask][df.columns[5:-1]].min()
        results[chainpair]["min"] = min_vals.to_dict()

    return results

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Compile Boltz prediction results.")
    parser.add_argument('-i', '--input', type=str, required=True, help="Directory containing Boltz prediction output")
    parser.add_argument('-o', '--output', type=str, required=True, help="Output path for compiled CSV")
    parser.add_argument('-c', '--copy', type=str, default=None, help="Directory to copy output CIF files (Optional)")

    args = parser.parse_args()

    all_metrics = []
    for results_dir in glob.glob(os.path.join(args.input, '*')):
        
        results_map = map_results(results_dir)
        if not results_map:
            continue
        
        confidence['id'] = results_map['binder_id']
        confidence |= read_confidence(results_map[confidence])
                                     
        if results_map['pae'] and results_map['structure']:
            ipsae_results = calculate_ipsae(results_map['pae'], results_map['structure'])

            confidence['min_ipsae'] = ipsae_results['A-B']['min']['ipSAE']
            confidence['lis'] = ipsae_results['A-B']['max']['LIS']
        else:
            confidence['min_ipsae'] = None
            confidence['lis'] = None

        all_metrics.append(confidence)

        if args.copy and results_map['structure']:
            copy_structure(results_map['binder_id'], results_map['structure'], args.copy)

    metrics_df = pd.DataFrame(all_metrics)
    metrics_df.rename(columns = {
        c: f"boltz2_{c}" for c in metrics_df.columns if c != 'id'
    }, inplace=True)

    metrics_df.to_csv(args.output, index=False)




