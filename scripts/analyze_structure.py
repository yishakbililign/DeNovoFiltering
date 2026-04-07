from pymol import cmd
import numpy as np
import pandas as pd
import argparse
import os
import glob

POLAR_AA = [
    "SER", "THR", "ASN", "GLN", "TYR", "CYS",
    "ASP", "GLU", "LYS", "ARG", "HIS"
]

def load_molecule(file: str, chain1: str, chain2: str, obj: str = "complex", cutoff: float = 5.0):
    """
    Load a bound structure into a PyMOL session and select the contact atoms.

    Parameters:
    -----------
    file : str
        Path to bound structure file.

    chain1 : str
        Target chain id in `obj`.

    chain2 : str
        Binder chain id in `obj`.

    obj : str
        Name of PyMOL object to load `file` into. Default is `"complex"`.

    cutoff : float
        Contact cutoff distance in angstroms. Default is 5.0.
    """

    cmd.delete(obj)
    cmd.load(file, obj)
    cmd.show("cartoon", obj)
    cmd.h_add(obj)
    cmd.dss(obj)
    cmd.set("solvent_radius", 1.4)
    cmd.select(
        "contacts",
        f"(chain {chain1} within {cutoff} of chain {chain2}) or "
        f"(chain {chain2} within {cutoff} of chain {chain1})"
    )

def get_hbonds(sel1: str, sel2: str, distance_cutoff: float = 3.2, angle_cutoff: float = 60.0) -> list[tuple]:
    """
    Find hydrogen bond partners between `sel1` and `sel2`.

    Parameters:
    -----------
    sel1, sel2 : str
        PyMOL selections to find hydrogen bonds between.

    distance_cutoff : float
        Distance cutoff between donor and acceptor atoms in angstroms. Default is 3.2.

    angle_cutoff : int
        Hydrogen bond angle cutoff in degrees. Default is 60.0.

    Returns:
    --------
    hbonds : list[tuple]
        List of hydrogen bond donor-acceptor pairs.
    """

    return cmd.find_pairs(sel1, sel2, mode=1, cutoff=distance_cutoff, angle=angle_cutoff)

def count_hbonds(chain1: str, chain2: str, obj: str = "complex") -> int:
    """
    Count the number of hydrogen bonds between `chain1` and `chain2` in `obj`.

    Parameters:
    -----------
    chain1 : str
        Target chain id in `obj`.

    chain2 : str 
        Binder chain id in `obj`.

    obj : str
        Name of PyMOL object containing a bound structure. Default is `"complex"`.

    Returns:
    --------
    num_hbonds : int
        Number of hydrogen bonds between `chain1` and `chain2`.
    """

    sel1 = f"chain {chain1} and {obj} and (donors | acceptors)"
    sel2 = f"chain {chain2} and {obj} and (donors | acceptors)"

    model = cmd.get_model(obj)
    pairs = get_hbonds(sel1, sel2)

    residue_pairs = set()
    for a, b in pairs:
        atom_a = model.atom[a[1]]
        atom_b = model.atom[b[1]]
        if atom_a.chain == chain1 and atom_b.chain == chain2:
            residue_pairs.add((atom_a.chain, atom_a.resi, atom_b.chain, atom_b.resi))
        elif atom_a.chain == chain2 and atom_b.chain == chain1:
            residue_pairs.add((atom_b.chain, atom_b.resi, atom_a.chain, atom_a.resi))
            
    return len(residue_pairs)

def count_residues(sele: str = 'contacts') -> tuple[int, int]:
    """
    Count the number of total and polar residues in a PyMOL selection.

    Parameters:
    -----------
    sele : str
        Name of PyMOL selection to count residues in. Default is `"contacts"`.

    Returns:
    --------
    num_residues : int
        Number of total residues in `sele`.

    num_polar_residues : int
        Number of polar residues in `sele`.
    """

    model = cmd.get_model(sele)

    residues = set()
    polar_residues = set()

    for a in model.atom:
        key = (a.chain, a.resi)
        residues.add(key)

        if a.resn in POLAR_AA:
            polar_residues.add(key)

    return len(residues), len(polar_residues)

def get_coords(sele = 'contacts') -> np.ndarray:
    """
    Get the heavy atom coordinates of atoms in a PyMOL selection.

    Parameters:
    -----------
    sele : str
        Name of PyMOL selection to get heavy atom coordinates from. Default is `"contacts"`.

    Returns:
    --------
    coords : ndarray
        An array of shape (N,3) with heavy atom (x,y,z) coordinates.
    """

    model = cmd.get_model(f"{sele} and not elem H")
    coords = np.array(
        [[a.coord[0], a.coord[1], a.coord[2]] for a in model.atom]
    )
    return coords

def fit_plane(coords: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """
    Mean center an array of coordinates and calculate least-squares plane through them.

    Parameters:
    -----------
    coords : np.ndarray
        An array of shape (N,3) with heavy atom (x,y,z) coordinates.

    Returns:
    --------
    Vh : np.ndarray
        An array of shape (3,3) with the orthonormal basis vectors of the least-squares plane.

    centered : np.ndarray
        An array of shape (N,3) with the mean centered `coords` coordinates.
    """

    # Subtract centroid for mean centered coordinates
    centroid = coords.mean(axis=0) 
    centered = coords - centroid

    # Compute SVD to find orthonormal basis vectors of least-squares plane
    _, _, Vh = np.linalg.svd(centered) 
    return Vh, centered

def interface_ss(chain: str, sele: str = 'contacts') -> tuple[float, float, float]:
    """
    Get the fraction of residues within a chain of a PyMOL selection that are assigned
    to each of the secondary structure classes (helix, sheet, loop).

    Parameters:
    -----------
    chain : str
        Chain id in `sele` to check secondary structure in.

    sele : str
        PyMOL selection containing `chain`. Default is `"contacts"`.

    Returns:
    --------
    frac_helix : float
        Fraction of `chain` residues in an alpha helix.

    frac_sheet : float
        Fraction of `chain` residues in a beta sheet.

    frac_loop : float
        Fraction of `chain` residues in a loop.  
    """

    total = cmd.count_atoms(f"{sele} and chain {chain} and name CA")
    helix = cmd.count_atoms(f"{sele} and chain {chain} and name CA and ss H")
    sheet = cmd.count_atoms(f"{sele} and chain {chain} and name CA and ss S")
    loop = cmd.count_atoms(f"{sele} and chain {chain} and name CA and not ss H+S")
    return helix/total, sheet/total, loop/total

def delta_sasa(chain1: str, chain2: str, obj: str = 'complex') -> tuple[float, float, float]:
    """
    Calculate the change in solvent accessible surface area for binding between `chain1`
    and `chain2` of `obj`.

    Parameters:
    -----------
    chain1 : str
        Target chain id in `obj`.

    chain2 : str
        Binder chain id in `obj`.

    obj : str
        PyMOL object containing `chain1` and `chain2`. Default is `"complex"`.

    Returns:
    --------
    dSASA : float
        Change in solvent accessible surface area.
    
    taget_sasa_unbound : float
        Unbound solvent accessible surface area of `chain1`.
    
    binder_sasa_unbound : float
        Unbound solvent accessible surface area of `chain2`.
    """

    cmd.set("dot_solvent", 1)
    sasa_complex = cmd.get_area(obj)
  
    cmd.create("target_unbound", f"{obj} and chain {chain1}")
    target_sasa_unbound = cmd.get_area("target_unbound")
    cmd.delete("target_unbound")

    cmd.create("binder_unbound", f"{obj} and chain {chain2}")
    binder_sasa_unbound = cmd.get_area("binder_unbound")
    cmd.delete("binder_unbound")

    dSASA = (target_sasa_unbound + binder_sasa_unbound) - sasa_complex
    return dSASA, target_sasa_unbound, binder_sasa_unbound 

def interface_planarity(sele: str = 'contacts') -> float:
    """
    Calculate the planarity of interface heavy atoms within `sele`.

    Planarity defined as the RMSD of interface atoms from the least-squares plane 
    through the atoms (Jones, Thornton 1996).

    Parameters:
    -----------
    sele : str
        PyMOL selection with interface atoms to analyze. Default is `"contacts"`.

    Returns:
    --------
    planarity : float
        RMSD of `sele` atoms from least-squares plane. 
    """

    coords = get_coords(sele)
    if coords.shape[0] < 3:
        return np.nan
    
    Vh, centered = fit_plane(coords)
    normal = Vh[-1] # normal vector to plane
    
    # RMSD of interface atoms from least-squares plane
    distances = np.dot(centered, normal)
    planarity = np.sqrt(np.mean(distances**2))
    return planarity

def interface_circularity(sele: str = 'contacts') -> float:
    """
    Calculate the circularity of interface heavy atoms within `sele`.

    Circularity defined as the ratio of the principal axes of the least-squares plane 
    through the interface atoms (Jones, Thornton 1996).

    Parameters:
    -----------
    sele : str
        PyMOL selection with interface atoms to analyze. Default is `"contacts"`.

    Returns:
    --------
    circularity : float
        Ratio of the principal axes of the least-squares plane through `sele` atoms. 
    """

    coords = get_coords(sele)
    if coords.shape[0] < 3:
        return np.nan
    
    Vh, centered = fit_plane(coords)
    v1, v2 = Vh[0], Vh[1] # basis vectors of plane

    # Project coordinates onto plane
    projected = np.stack([
        np.dot(centered, v1),
        np.dot(centered, v2)
    ])

    # Perform PCA and get ratio of principal axes
    cov = np.cov(projected.T)
    eigvals = np.linalg.eigvalsh(cov)
    circularity = np.sqrt(eigvals[1]/eigvals[0])
    return circularity

def process_structures(files: list[str], source: str, chain1: str, chain2: str) -> pd.DataFrame:
    """
    Load and extract structural features from a set of bound structure CIF files. 

    Parameters:
    -----------
    files : list[str]
        List of CIF file paths of bound structures. Filenames should follow the format
        "<id>_<`source`>.cif", where <id> is a unique identifier.
    
    source : str
        Structure prediction tool used in `files` file naming before ".cif" extension.

    chain1 : str
        Target chain id in CIF files.
    
    chain2 : str
        Binder chain id in CIF files.

    Returns:
    --------
    results : pd.DataFrame
        Dataframe of calculated structure features. The results for each structure file in 
        `files` are written, with the <id> field of the filename in the `id` column.
    """    

    results = pd.DataFrame(
        columns = [
            'id', 
            'num_hbonds',
            'num_contact_residues',
            'num_contact_residues_polar',
            'binder_interface_helix',
            'binder_interface_sheet',
            'binder_interface_loop',
            'target_interface_helix',
            'target_interface_sheet',
            'target_interface_loop',
            'dSASA',
            'binder_SASA',
            'target_SASA',
            'interface_planarity',
            'interface_circularity',
        ]
    )

    for f in files:
        load_molecule(f, chain1, chain2)
        f_name = os.path.basename(f)
        f_id = f_name.replace(f'_{source}.cif', '')

        row = {}
        row['id'] = f_id
        row['num_hbonds'] = count_hbonds(chain1, chain2)

        total, polar = count_residues()
        row['num_contact_residues'] = total
        row['num_contact_residues_polar'] = polar

        target_helix, target_sheet, target_loop = interface_ss(chain1)
        binder_helix, binder_sheet, binder_loop = interface_ss(chain2)

        row['target_interface_helix'] = target_helix
        row['target_interface_sheet'] = target_sheet
        row['target_interface_loop'] = target_loop

        row['binder_interface_helix'] = binder_helix
        row['binder_interface_sheet'] = binder_sheet
        row['binder_interface_loop'] = binder_loop

        dSASA, target_sasa, binder_sasa = delta_sasa(chain1, chain2)
        row['dSASA'] = dSASA
        row['binder_SASA'] = binder_sasa
        row['target_SASA'] = target_sasa

        row['interface_planarity'] = interface_planarity()
        row['interface_circularity'] = interface_circularity()
        results.loc[len(results)] = row

    return results

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Extract structural features from protein-protein complex structures")
    parser.add_argument('-i', '--input', type=str, required=True, help="Input directory of CIF files")
    parser.add_argument('-o', '--output', type=str, required=True, help="Output csv path")
    parser.add_argument('-s', '--source', type=str, default = 'boltz2', help="Structure prediction source")
    parser.add_argument('-t', '--target', type=str, default = 'A', help="Chain id of target")
    parser.add_argument('-b', '--binder', type=str, default = 'B', help="Chain id of binder")

    args = parser.parse_args()

    if not os.path.exists(args.input):
        raise FileNotFoundError("Input directory not found: ", args.input)
    
    cif_files = glob.glob(os.path.join(args.input, f'*_{args.source}.cif'))
    if not cif_files:
        raise FileNotFoundError("No CIF files found in directory: ", args.input)
    
    results = process_structures(cif_files, args.source, args.target, args.binder)
    results.to_csv(args.output, index=False)
    

