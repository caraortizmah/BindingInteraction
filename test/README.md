# The MHCBI pipeline test

The Python checks run against the files in this folder and need none of the external
programs. They need Python 3.11 or later. Run these commands from the root of the repository.
The first line creates a virtual environment, because recent Linux distributions do not let
`pip` install into the Python of the system:

    python3 -m venv ~/.venvs/mhcbi
    source ~/.venvs/mhcbi/bin/activate
    pip install -e ".[test]"
    pytest

If the first command reports that `ensurepip` is not available, install the package
`python3-venv` with the package manager of the distribution.

Inside the container of `docker/README.md`, the first and the third commands are different,
because the image has no `python3-venv`. From the root of the clone in the work directory:

    python3 -m venv --without-pip ~/.venvs/mhcbi
    source ~/.venvs/mhcbi/bin/activate
    pip3 --python ~/.venvs/mhcbi/bin/python install -e ".[test]"
    pytest

The environment is created once. In a new terminal, only the `source` line is repeated.
The container has its own environment, separate from the one of the host.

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

## Where the test works

The test is started from `./setup.sh`, option 2. It works in `~/mhcbi-test`, with one folder for each of the two tests, and writes nothing inside the installation. To use another directory, give its full path:

    MHCBI_TEST=/full/path ./setup.sh

If a folder has results from a previous test, the script asks before deleting them.

## The reference sets

The PDB files of `si_short` and `si_straight` are the structures that the current pipeline
builds, from the runs of December 2026. A run is compared with them on composition, not on
energies. The structures of 2020, which they replace, are in the tag `v2.1.0`, and
`structural-comparison.md` records how the two compare. See
`../docs/adr/0011-validation-is-structural-not-numerical.md`.

## Additional files

The test folder contains two folders named as `si_short` and `si_straight`.
Each folder contains 9 PDB structures (`MOPAC outputs`) from the end of the third stage: the complex (`C_`), the receptor (`R_`) and the ligand (`L_`) of three variants.

Additionally, these folders have FMO GAMESS input obtained using GUI Facio in default conditions for fragmenting PDB structures (`MOPAC outputs`).
Only for testing the `MHCBI pipeline` those GAMESS input files are contained inside the `test` folder for calculating binding energies (BE) using FMO in GAMESS.

**The GAMESS input files (`.inp`) are older than the PDB structures beside them.** They were made from the structures of 2020, because the current runs produce no `.inp`. A `.inp` and a `.pdb` with the same name do not describe the same geometry, and in P06 of `si_short` they do not hold the same residue: the `.inp` was made with a lysine at position 16, and the `.pdb` holds an aspartic acid.

For running your own `projects` you need GUI Facio for converting a PDB structure into an FMO GAMESS input file.
