# BindingInteraction

By Carlos Andres Ortiz Mahecha.

[![Release](https://img.shields.io/github/v/release/caraortizmah/BindingInteraction)](https://github.com/caraortizmah/BindingInteraction/releases)
[![License: AGPL v3](https://img.shields.io/badge/License-AGPL%20v3-blue.svg)](https://www.gnu.org/licenses/agpl-3.0)
[![Environment](https://img.shields.io/badge/environment-Docker%2C%20built%20locally-blue)](docker/README.md)
[![Decisions](https://img.shields.io/badge/docs-ADRs-blue)](docs/adr/)

`MHC Binding Interaction (MHCBI)` calculates receptor-ligand binding energies for
peptide-MHC complexes with semi-empirical quantum mechanics. It drives five external
programs through one pipeline: buried waters are placed with the VMD Dowser plugin,
protonation states assigned with PROPKA, residues substituted with the Dunbrack rotamer
library in UCSF Chimera, and geometries optimised and energies computed with MOPAC under
MOZYME and an implicit water model. The method is published in
[Journal of Chemical Information and Modeling, 2019](https://doi.org/10.1021/acs.jcim.9b00672)
and [Briefings in Bioinformatics, 2021](https://doi.org/10.1093/bib/bbab171). It applies to
MHC class I and class II, and to other non-covalent receptor-ligand systems.

**Status:** 2.1.0. The pipeline runs again on current software, five years after the stack
it was written against went out of reach. The commands are unchanged from 2.0.0; the
environment is rebuilt and the structures it produces are verified against the 2020
reference. The move from shell to Python is under way: stage 1 does one conversion in Python,
with the same result. See the [CHANGELOG](CHANGELOG.md),
[test/structural-comparison.md](test/structural-comparison.md) and
[docs/adr/](docs/adr/).

```mermaid
flowchart TB
    P["Receptor-ligand complex<br/>one PDB structure"] --> S1
    subgraph S1["Stage 1 - Optimisation, six steps"]
        direction LR
        A["Buried waters placed<br/>Dowser, the VMD plugin"] --> B["Joined and converted<br/>Open Babel 3<br/>identifiers restored"] --> C["Protonation<br/>PROPKA states<br/>hydrogens added"] --> D["OptH<br/>hydrogens only, heavy<br/>atoms at crystal positions"] --> E["Optall<br/>every atom, restrained<br/>to the OptH geometry"] --> F["Waters removed<br/>the noW structure"]
    end
    M["Mutation list<br/>positions and residues"] --> S2
    S1 --> S2
    subgraph S2["Stage 2 - Substitutions"]
        direction LR
        G["Chimera swapaa<br/>Dunbrack rotamer library"] --> H["Restricted optimisation<br/>a 2 angstrom sphere<br/>around the substitution"] --> I["Residue charges<br/>recorded per amino acid"]
    end
    S2 --> S3
    subgraph S3["Stage 3 - Binding energy"]
        direction LR
        J["One geometry,<br/>split three ways:<br/>PL, P and L"] --> K["Single points<br/>MOPAC MOZYME, PM6-D3H4X<br/>COSMO implicit water"] --> L["BE = E(PL)<br/>- E(P) - E(L)"]
    end
    S3 --> OUT["Binding energy per variant<br/>and the final PDB structures"]
    OUT -.-> FMO["Stage 4 - FMO at DFTB3 in GAMESS<br/>in the code, out of scope"]
```

Hydrogens are optimised before the heavy atoms because they are about half the atoms of a
biomolecule and the crystallographic heavy-atom positions are a good reference for them.
The full optimisation then starts from a structure that is already half relaxed and is
restrained to it, which keeps it close to the crystal and makes it converge far faster than
optimising everything at once. This is how the method cleans crystal structures, and it is
described in the papers above.

## Aim

The `MHCBI` pipeline automates the binding-energy methodology for MHC-like systems, which
needs several replications to estimate a receptor-ligand interaction. It is an open-source
tool under the AGPL-3.0-or-later licence and is meant to be adapted, modified or used according to
the needs of whoever runs it.

## Installing

The five external programs have moved on by several major versions since 2020 and one of
them, MOPAC2016, is no longer licensed. The supported way to get them is the image in
[`docker/`](docker/README.md), which pins MOPAC 23.2.6, VMD 1.9.3 with the Dowser plugin,
UCSF Chimera 1.20, Open Babel 3.1.1 and PROPKA 3.5.1. It is built on your machine and is
not distributed; VMD and Chimera require you to accept their licences and download them
yourself. Read [`docker/README.md`](docker/README.md) first, including its note on keeping
Docker off when it is not in use.

Installing the programs directly on the host also works. The versions are listed under
Requirements below.

### Download

    $ git clone https://github.com/caraortizmah/BindingInteraction.git

### Setting up the pipeline

The `MHCBI` pipeline is mostly written in Shell script, with Python and Tcl for driving the
programs that are normally used through a graphical interface, such as Dowser in VMD and
the Dunbrack library in Chimera.

Follow the instructions which appear while executing every step:

1st step: initialize the `MHCBI` pipeline

    $ chmod +x init.sh
    $ ./init.sh

2nd step: configure all pipeline scripts and set paths for external programs

    $ ./setup.sh

  Complete all setup steps in order

    1. Paths for all the required external programs
    2. Test the pipeline

3rd step: configure a work directory and run the pipeline

    $ ./pre-run.sh

  Complete all pre-run steps in order

    1. Paths for the work and PDB structure.
    2. Configure folders and directories for the user project.
    3. Run pipeline on user project.

### Installing the Python command `mhcbi`

From the root of the clone. The first line creates a virtual environment, because recent
Linux distributions do not let `pip` install into the Python of the system:

    $ python3 -m venv ~/.venvs/mhcbi
    $ source ~/.venvs/mhcbi/bin/activate
    $ pip install -e .

If the first command reports that `ensurepip` is not available, install the package
`python3-venv` with the package manager of the distribution.

Inside the container of [`docker/README.md`](docker/README.md) the first and the third
commands differ, because the image has no `python3-venv`:

    $ python3 -m venv --without-pip ~/.venvs/mhcbi
    $ source ~/.venvs/mhcbi/bin/activate
    $ pip3 --python ~/.venvs/mhcbi/bin/python install -e .

The environment is created once. In a new terminal only the `source` line is repeated, and
each container has its own environment. `mhcbi --version` reports the version in use. To run
the offline checks as well, install `".[test]"` in place of `.` and see
[`test/README.md`](test/README.md).

### Configuring a project with `mhcbi`

The Python command `mhcbi` does the configuration of `./pre-run.sh`, steps 1 and 2, from a
clone:

    $ mhcbi check
    $ mhcbi configure --pdb structure.pdb

The project is created in the results directory, `~/mhcbi-results` by default, or the one
given with `--results`. The program paths are recorded, so the next project does not ask for
them. An existing project is not touched, unless `--update` is given: it renews the scripts
and paths and keeps the substitution list and the results.

A new project starts with an example list of substitutions. Write yours in
`mutations/listm.log`, then run the project from its folder:

    $ cd ~/mhcbi-results/structure
    $ bash source/run_mhcbi.sh

This runs everything with no questions. `bash source/run.sh` opens the menu, which also runs
the stages one by one. `mhcbi configure` prints these commands when it ends.

## Notepadding

For further information read all documentation available in the `docs` folder.
[`docs/project-state.md`](docs/project-state.md) records where the project stands and the
decisions in force; [`docs/adr/`](docs/adr/) records why each one was taken.
[`docs/developers.md`](docs/developers.md) is for changing the code: how to check a change and
try it in the container.

### Additional handling

The image in [`docker/`](docker/README.md) is the environment of 2.1.0. It is built from
the pinned current versions listed below, and it is the environment both test systems were
run in for this release. It is the supported way to get the external programs.

## Requirements

### Linux text processing tools

* grep
* cut
* awk
* gawk
* sed
* vim

### External programs

Versions as pinned in the Docker image and verified in 2.1.0.

* [MOPAC 23.2.6](https://github.com/openmopac/mopac) - the open-source MOPAC. Replaces
  MOPAC2016, whose licence server was retired; see
  [ADR 0001](docs/adr/0001-reference-and-validation-strategy.md)

* [VMD 1.9.3](https://www.ks.uiuc.edu/Research/vmd/), text mode, with the
  [Dowser plugin](http://www.ks.uiuc.edu/Research/vmd/plugins/dowser/) version 1.1

* [Dowser](https://github.com/caraortizmah/dowser) - non-official GitHub repository, the
  build used here

* [UCSF Chimera 1.20](https://www.cgl.ucsf.edu/chimera/download.html)

* [Open Babel 3.1.1](https://openbabel.org/) - version 3 relabels joined molecules where
  version 2 did not, which the pipeline now corrects; see
  [ADR 0009](docs/adr/0009-restore-identifiers-after-the-open-babel-join.md)

* [PROPKA 3.5.1](https://github.com/jensengroup/propka) - it protonates one histidine that
  PROPKA 3.1 did not; see
  [ADR 0010](docs/adr/0010-propka-version-and-the-protonation-of-his-p-12.md)

* Python 3.11 or later, for stage 1 and for the `mhcbi` command

    Optional, for stage 4, which is out of scope in this release

* [GAMESS](https://www.msg.chem.iastate.edu/GAMESS/download/register/) - Gordon Group page

* [Facio FMOutil](http://zzzfelis.sakura.ne.jp/) - Facio page. Molecules must be fragmented
  before an FMO single point, and Facio does that fragmentation. It has a non-open-source
  licence and is not driven by `MHCBI` in script mode

### Citing the software used

VMD and UCSF Chimera require, as a condition of their licences, that publications
acknowledge their use by citation. The required citations, the licence terms of every
external program, and the origin of the third-party material distributed with this
pipeline are recorded in [`THIRD-PARTY`](THIRD-PARTY).

## Licence

AGPL-3.0-or-later. Components distributed with the pipeline that are not its own work, such as the
VMD Dowser plugin file and the DFTB3 3OB parameter set, are listed in
[`THIRD-PARTY`](THIRD-PARTY) and are not covered by that licence.

## Referring to and citing the `MHCBI` pipeline

Please cite the following reference in publications:

*   Ortiz-Mahecha, Carlos A., Bohorquez, Hugo J., Agudelo, William A., Patarroyo, Manuel A., Patarroyo, Manuel E. and Suarez, Carlos F. ["Assessing peptide binding to MHC II: An accurate semi-empirical quantum mechanics-based proposal."](https://doi.org/10.1021/acs.jcim.9b00672) Journal of Chemical Information and Modeling, 2019, 59(12), 5148-5160. - DOI: 10.1021/acs.jcim.9b00672
*   Ortiz-Mahecha, Carlos A., Agudelo, William A., Patarroyo, Manuel A., Patarroyo, Manuel E. and Suarez, Carlos F. ["MHCBI: a pipeline for calculating peptide-MHC binding energy using semi-empirical quantum mechanical methods with explicit/implicit solvent models."](https://doi.org/10.1093/bib/bbab171) Briefings in Bioinformatics, 2021, 1-8. DOI: 10.1093/bib/bbab171
