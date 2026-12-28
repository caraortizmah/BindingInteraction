# MHCBI 2.2.0 - state and findings report

Date: 2026-12-28
Released: 2.2.0, tagged `v2.2.0` over `v2.1.0`.

This report records what the 2.2.0 cycle was: the state it started from, the claim it
carries, the plan it completed, the decisions it discharged and the limitations it ships
with. It is kept unchanged, apart from dated corrections. `docs/project-state.md` holds only
what is still to be done.

**What 2.0.0 and 2.1.0 were is recorded in `docs/archive/project-state-2.0.0.md` and
`docs/archive/project-state-2.1.0.md`.** The first holds the environment that last worked,
the file formats as used, the reference calculation and the measurements of the code. The
second holds the return to current software.

## The claim of 2.2.0

**The pipeline is maintainable, and it computes what it computed before.** Installation and
configuration are one Python command, a project's results live outside the code, the test
harness can fail, the reference sets are structures of the current software, and stage 1
runs its first Python module. Nothing in this release changes the method.

The evidence that the method is unchanged: real short tests in the container at steps 1, 11,
9 and 4, each 19 jobs passed and 0 failed, and the first complete project created by
`mhcbi`. The composition of the nine final structures matches the reference set, hydrogens
included, in every run that was compared.

## Where the cycle started

The repository was 2.1.0, tagged `v2.1.0` on 2026-12-26. The pipeline ran again on current
software in a locally built Docker image, but:

- installation was eight shell scripts that moved files inside the clone;
- a project was written inside the clone, mixing results with code;
- the test harness counted abnormal MOPAC endings as passes, so it could not fail;
- the reference sets were the 2020 structures, which the current software cannot reproduce
  atom for atom;
- 18 code files were unreachable from the real entry points, and one script did not parse;
- the Python modules written in 2.1.0 were not called by the pipeline;
- 71 files carried e-mail addresses, and several carried a developer's home path.

## What the cycle delivered

**The `mhcbi` command.** `mhcbi configure` creates a project, `mhcbi check` reports each of
the five external programs with its version, and `mhcbi --version` reports the release. The
configuration is one JSON file for each user (D40). `./init.sh` and the shell entry points
keep working beside it and are not replaced until 3.0.0 (D37).

**Results outside the code.** A project is created in the results directory, by default
`~/mhcbi-results`, which the container mounts from the host (D38, D39). An existing project
is not touched without `--update`. The DFTB3 parameter set, 76.7 MB, is copied only when
GAMESS is configured (D43).

**A test harness that can fail.** A MOPAC job counts as passed only when it prints
`ENDED NORMALLY` **and** writes its `.arc`, because MOPAC prints that banner even when it
refuses the geometry (D44). Every job is listed by name. `test/test_harness.py` checks the
harness itself against a fabricated run (D45).

**Reference sets of the current software.** `test/si_short` and `test/si_straight` hold the
structures the current pipeline produces, justified in `test/structural-comparison.md`. The
nine GAMESS FMO `.inp` files in each folder are still those built from the 2020 structures,
and `test/README.md` says so.

**The first Python called by the pipeline.** `source/part3.sh` converts the optimised
archive to PDB with `BindingInteraction/structure.py`, and `source/arc_to_pdb.sh` is
deleted. The file written is identical to the file the shell script wrote, on the 2020
archive evidence and on both real runs of December 2026 (D9).

**A repository with nothing dead in it.** Nine files deleted, including four Python modules
that nothing called and `source/dowser.tcl`, which was copied into every project and never
loaded (ADR 0006 Revision 1, D10, D30). The commented code of `source/dowser_beta.tcl` is
removed: 924 lines to 533, with the same calls to VMD and Dowser.

**Licence and packaging.** AGPL-3.0-or-later, third-party components recorded in
`THIRD-PARTY`, and `pyproject.toml` with one version number as the single source (D46).

**Privacy.** E-mail addresses removed from 71 files and paths with a user name removed. The
author's name stays, and `pyproject.toml` keeps one contact address.

**Documentation.** `docs/developers.md` for changing the code, the installation of the
Python in the README, the Docker guide rewritten for the first time and every time, and one
line at the top of the seven old documents saying which release they describe.

## The plan, completed

| Step | What |
| --- | --- |
| 1 | `mhcbi` installer in Python, which does not modify the clone |
| 2 | `mhcbi check`, each program found or missing, with version |
| 3 | Offline tests: `validate.py` and `test/test_structural.py` |
| 4 | `structure.py` called by the pipeline, one script converted as proof |
| 6 | AGPL-3.0, `THIRD-PARTY`, `pyproject.toml`, one version number |
| 8 | Closed in 2.1.0 without a tolerance (ADR 0011) |
| 9 | The broken and unreachable files deleted |
| 9a | This checkpoint |
| 10 | Which release the old documentation describes, in seven files |
| 11 | The results directory |
| 12 | A test harness that can fail |
| 13 | Reference sets replaced by current structures |
| 14 | E-mail addresses and Open Babel 2 branches removed |

Steps 5 and 7 were in this plan and are moved. Step 7, BFGS and `1SCF`, changes what is
computed, so it carries its own release and follows the logging. Step 5, quoting and
`set -u` over 358 expansions, is to be discussed again: Python will replace many of those
scripts, and the work would be removed with them.

## Decisions discharged by this cycle

They are recorded here and are no longer repeated in the project state.

| ID | Decision | ADR |
| --- | --- | --- |
| D9 | One Python module owns the structure file format; one script converted in this phase as proof | 0002 |
| D10 | The four old Python modules, which nothing called, are removed. `__init__.py` is kept, because the Python package needs it | 0006 |
| D14 | The requirement checker is named `mhcbi check` | 0002 |
| D30 | `source/dowser.tcl` is removed, after the legacy pipeline has run. The pipeline copied this file but never loaded it: VMD provides its own. `source/dowser_beta.tcl` stays, with its licence | 0006 |

## What the cycle measured

- 45 offline checks, on Python 3.11, 3.12, 3.13 and 3.14.
- Real short tests in the container at steps 1, 11, 9 and 4, each 19 jobs passed and 0
  failed, and the first complete project created by `mhcbi`.
- The structural comparison of the last three runs: 11 checks that a run is internally
  consistent and 9 against the reference set, all passed, with no difference in hydrogens.
- `source/dowser_beta.tcl`: 924 lines before, 533 after, same 52 calls to VMD and Dowser.
- The conversion in Python: identical output on 6225 atoms of the 2020 archive and on the
  726 and 3100 atoms of the two runs of December 2026.

## Known limitations at 2.2.0

- **The scripts still differ from what produced the published results** in the optimisation
  keywords: BFGS for hydrogens and `1SCF` for partial optimisations (D17, step 7).
- **Energies are not compared across program generations** (D33, ADR 0011). The validation is
  structural. PROPKA 3.5.1 assigns protonation differently from 3.1 in places, and that
  difference is documented, not removed (D32).
- **Two faults are silent.** Chimera can substitute nothing without reporting an error, and
  the join of the waters can double the structure. `BindingInteraction.validate` finds both
  after a run, but no script stops when they happen. They are addressed with the logging.
- **Open Babel places the hydrogens of an isolated water at random.** Accepted as a risk on
  2026-12-27: the optimisations that follow are expected to soften it. Not measured.
- **358 unquoted expansions remain** in the shell scripts, with 29 shellcheck errors
  (step 5).
- **Stage 4, GAMESS and FMO, is unchanged and untested in this cycle** (D19).
- **The user manual is the 2020 one.** The seven old documents say which release they
  describe; a manual written a part at a time, with every step, is planned.
- **`configure` and `Makefile` are still in the repository.** They are the installation route
  of 2019, which `./init.sh` replaced in 2020, and `make` has stopped with an error since
  2019-08-23. Their removal is to be discussed.
