# The MHCBI pipeline test

The Python checks run offline, against the files in this folder. Install the package
first, then run them:

    pip install -e .[test]
    pytest

The `MHCBI test` is aimed at testing that the pipeline uses all the specialized programs and has been correctly configured.

## Notepadding

First, ensure that you have read all documentation available in the `docs` folder prior to attempting to use this specific information.

## Test core

The `MHCBI pipeline` has two tests, each built from a PDB structure:

     1. The `short test` uses a shortened 1BX2, an MHC class II molecule constituted by:
         a 14-residue peptide as ligand and
         a reduced part of the binding region (alpha helical) as receptor.

     2. The `straight test` uses 3OXS, an MHC class I molecule constituted by:
         a 10-residue peptide as ligand and
         the whole peptide-binding region (alpha helices and beta sheet) as receptor.
         The rest of the molecule is not included.

They differ in size: 47 residues in the short test and 178 in the straight test, which also holds 76 crystallographic waters.

## The reference sets and the current structures

`si_short` and `si_straight` hold the structures produced in 2020, under the software of
that time. They remain here as the historical reference.

They are no longer the expectation a run is judged against. `structural-comparison.md`
records what the 2026 pipeline builds, how it compares with these sets, and why the
comparison is made on composition rather than on energies. The sets are replaced by
structures from the current pipeline in 2.2.0. See
`../docs/adr/0011-validation-is-structural-not-numerical.md`.

## Additional files

The test folder contains two folders named as `si_short` and `si_straight`.
Each folder contains the PDB structures of the 2020 runs (as `MOPAC outputs`), obtained during the third stage end (calculations folder) using MOPAC.

Additionally, these folders have FMO GAMESS input obtained using GUI Facio in default conditions for fragmenting PDB structures (`MOPAC outputs`).
Only for testing the `MHCBI pipeline` those GAMESS input files are contained inside the `test` folder for calculating binding energies (BE) using FMO in GAMESS.

The amount of PDB structures in these folders are equal to the amount of GAMESS input files ready for calculating BE using DFTB3 under FMO framework.
For running your own `projects` you need GUI Facio for converting a PDB structure into an FMO GAMESS input file.
