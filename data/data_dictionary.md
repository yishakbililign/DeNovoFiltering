# Data Dictionary

---

## Core Identifiers & Metadata

| Column | Example | Source | Type | Category | Description |
|------|--------|--------|------|----------|-------------|
| id | azure-wolf-maple | Proteinbase | string | Identifier | Unique internal protein design ID |
| name | control-6CMI_3 | Proteinbase | string | Identifier | Human-readable construct name |
| author | adaptyv-bio | Proteinbase | string | Metadata | Design author or organization |
| designMethod | boltzgen | Proteinbase | string | Metadata | Protein generation method |
| design_class | scFv | Proteinbase | string | Protein Structure | Construct class |
| classification | Mainly Beta | Proteinbase | string | Protein Structure | Dominant secondary structure |
| target | nipah-glycoprotein-g | Proteinbase | string | Binding & Affinity | Intended binding target |

---

## Amino Acid Sequence

| Column | Example | Source | Type | Category | Description |
|------|--------|--------|------|----------|-------------|
| sequence | EVQLVQSGAEVKKR... | Proteinbase | string | Amino Acid Sequence | Primary protein sequence |
| sequence_length | 254 | Calculated for Expression | integer | Amino Acid Sequence | Length of amino acid chain |

---

## Expression & Developability

| Column | Example | Source | Type | Category | Description |
|------|--------|--------|------|----------|-------------|
| expressed | True | Proteinbase | boolean | Expression | Successfully expressed protein |
| expression-yield | 27134.8 | Proteinbase | float | Expression | Protein yield |
| predicted_solubility | 0.55 | Calculated for Expression | float | Expression | ML-predicted solubility from NetSolP |
| predicted_usability | 0.39 | Calculated for Expression | float | Expression | Composite developability score from NetSolP |
| instability_index | 51.66 | Calculated for Expression | float | Physicochemical | Stability prediction |
| mw | 27134.8 | Calculated for Expression | float | Physicochemical | Molecular weight (Da) |
| pI | 8.81 | Calculated for Expression | float | Physicochemical | Isoelectric point |

---

## Binding & Affinity

| Column | Example | Source | Type | Category | Description |
|------|--------|--------|------|----------|-------------|
| binding | True | Proteinbase | boolean | Binding | Binding detected |
| binding_strength | Strong | Proteinbase | string | Binding | Qualitative binding class |
| kd | 4.8e-09 | Proteinbase | float | Binding | Dissociation constant |
| num_hbonds | 15 | Calculated for Binding | integer | Binding | Interface hydrogen bonds |
| num_contact_residues | 83 | Calculated for Binding | integer | Binding | Interface residues |
| num_contact_residues_polar | 47 | Calculated for Binding | integer | Binding | Polar interface residues |

---

## Interface Geometry

| Column | Example | Source | Type | Category | Description |
|------|--------|--------|------|----------|-------------|
| binder_interface_helix | 0.35 | Calculated for Binding | float | Structure | Helical fraction (binder) |
| binder_interface_sheet | 0.0 | Calculated for Binding | float | Structure | Sheet fraction (binder) |
| binder_interface_loop | 0.65 | Calculated for Binding | float | Structure | Loop fraction (binder) |
| target_interface_helix | 0.0 | Calculated for Binding | float | Structure | Helical fraction (target) |
| target_interface_sheet | 0.23 | Calculated for Binding | float | Structure | Sheet fraction (target) |
| target_interface_loop | 0.77 | Calculated for Binding | float | Structure | Loop fraction (target) |
| interface_planarity | 4.64 | Calculated for Binding | float | Geometry | Interface flatness |
| interface_circularity | 0.80 | Calculated for Binding | float | Geometry | Interface compactness |

---

## Surface Area Metrics

| Column | Example | Source | Type | Category | Description |
|------|--------|--------|------|----------|-------------|
| dSASA | 2935.7 | Calculated for Binding | float | Structure | Buried interface surface area |
| binder_SASA | 5409.1 | Calculated for Binding | float | Structure | Binder surface area |
| target_SASA | 23082.2 | Calculated for Binding | float | Structure | Target surface area |

---

## Secondary Structure Breakdown

| Column | Example | Source | Type | Category | Description |
|------|--------|--------|------|----------|-------------|
| frac_helix | 0.047 | Calculated for Expression | float | Secondary Structure | Helical residue fraction |
| frac_sheet | 0.433 | Calculated for Expression | float | Secondary Structure | Beta-sheet fraction |
| frac_loop | 0.520 | Calculated for Expression | float | Secondary Structure | Loop fraction |
| max_helix_run | 3 | Calculated for Expression | integer | Secondary Structure | Longest continuous helix |
| max_helix_density | 0.143 | Calculated for Expression | float | Secondary Structure | Highest local helix density |

---

## Helix Quality & Electrostatics

| Column | Example | Source | Type | Category | Description |
|------|--------|--------|------|----------|-------------|
| prolines_in_helix | 2 | Calculated for Expression | integer | Helix Stability | Proline residues in helices |
| proline_helix_ratio | 0.167 | Calculated for Expression | float | Helix Stability | Proline frequency in helices |
| ke_in_helix | 2 | Calculated for Expression | integer | Electrostatics | Lys/Glu residues in helices |
| ke_helix_ratio | 0.167 | Calculated for Expression | float | Electrostatics | Charged helix fraction |

---

## Sequence Composition Statistics

| Column | Example | Source | Type | Category | Description |
|------|--------|--------|------|----------|-------------|
| aa_entropy | 3.97 | Calculated for Expression | float | Sequence Statistics | Amino-acid diversity |
| EE_count | 0 | Calculated for Expression | integer | Electrostatics | Glu–Glu pair count |
| EE_ratio | 0.0 | Calculated for Expression | float | Electrostatics | Glu–Glu frequency |
| cysteine_count | 4 | Calculated for Expression | integer | Sequence Statistics | Number of cysteines |
| C_ratio | 0.0157 | Calculated for Expression | float | Sequence Statistics | Cysteine fraction |
| aromaticity | 0.11 | Calculated for Expression | float | Physicochemical | Aromatic residue fraction |
| gravy | -0.42 | Calculated for Expression | float | Physicochemical | Hydropathy score |
| charge_pH7 | 3.9 | Calculated for Expression | float | Physicochemical | Net charge at pH 7 |

---

## ML Predictions & Structural Models

| Column | Example | Source | Type | Category | Description |
|------|--------|--------|------|----------|-------------|
| proteinmpnn_score | 1.503 | Proteinbase | float | ML Prediction | Sequence likelihood |
| redesigned_proteinmpnn_score | 0.854 | Proteinbase | float | ML Prediction | Post-redesign likelihood |
| proteinmpnn_seq_recovery | 0.511 | Proteinbase | float | ML Prediction | Sequence recovery |
| esmfold_plddt | 77.0 | Proteinbase | float | ML Prediction | Structure confidence |
| esmfold_structure_prediction | URL | Proteinbase | string | Structure | Link to ESMFold model |

---

## Boltz2 Metrics

The following metrics are produced by the Boltz2 probabilistic structure and docking model either from Proteinbase for binders targeting nipah-glycoprotein-g or calculated by the team for other targets.
### Determinism Note
These values are **stochastic and non-deterministic** and may vary between inference runs. They are intended for **comparative ranking and model confidence assessment**, not absolute measurement.


| Column | Example | Source | Type | Category | Description |
|------|---------------------------|--------|------|----------|-------------|
| boltz2_structure_prediction | CIF URL | Proteinbase | string | Protein Structure | Link to Boltz2-predicted complex structure |
| boltz2_plddt | 0.8095 | Proteinbase | float | ML Prediction | Mean per-residue confidence score (pLDDT-like) |
| boltz2_pdockq | 0.0183 | Proteinbase | float | ML Prediction | Predicted DockQ score estimating docking quality |
| boltz2_pdockq2 | 0.0073 | Proteinbase | float | ML Prediction | Alternative DockQ-style docking confidence |
| boltz2_min_ipsae | 0.2111 | Proteinbase | float | ML Prediction | Minimum interfacial predicted alignment error |
| boltz2_ptm | 0.8210 | Proteinbase | float | ML Prediction | Predicted global TM-score |
| boltz2_iptm | 0.6458 | Proteinbase | float | ML Prediction | Predicted interface TM-score |
| boltz2_lis | 0.0669 | Proteinbase | float | ML Prediction | Local interface confidence score |
| boltz2_complex_iplddt | 0.7913 | Proteinbase | float | ML Prediction | pLDDT-like confidence for full complex |
| boltz2_complex_pde | 0.7818 | Proteinbase | float | ML Prediction | Predicted distance error for complex |


## Notes

- Proteinbase columns are canonical
- All calculated and reported metrics are deterministic and reproducible given the same input data, unless explicitly noted otherwise.
- ML scores are comparative, not experimental
