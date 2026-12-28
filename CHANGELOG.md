# Changelog

All notable changes to the MHCBI pipeline are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html),
with one documented departure recorded in `docs/adr/0005-version-numbering.md`.

## [Unreleased]

Work towards 2.3.0: an audit of the Python code and its tests by concept, `mhcbi run` and
`mhcbi test`, a record of what each run leaves behind, and the logging that makes the two
silent faults visible. The manual grows with every step. See
`docs/archive/project-state-2.2.0.md` for what 2.2.0 left open.

## [2.2.0] - 2026-12-28

**The pipeline is maintainable, and it computes what it computed before.** Installation and
configuration are one Python command, a project's results live outside the code, the test
harness can fail, the reference sets are structures of the current software, and stage 1
runs its first Python module.

Nothing here changes the method. The shell entry points keep working, so a reader of the
2020 manual can still follow it. What the cycle was, measured and left open is in
`docs/archive/project-state-2.2.0.md`.

### Added

- `pyproject.toml`. The Python installs with `pip install -e .`, which puts `mhcbi` on the
  path and makes `BindingInteraction` importable without help. The modules use the standard
  library alone, so pip installs no dependencies; the pipeline's own requirements are the
  five external programs, which pip does not install. Python 3.11 or later is required, as
  ADR 0002 states. The version is written once, in `BindingInteraction/__init__.py`.
  `MANIFIEST.in`, misspelled and never read, is removed. `setup.py` and `setup.cfg` are also
  removed: they declared version 1.0.1 against the current 2.1.0, a universal Python 2 and
  3 wheel, and an entry point of their own
- `docs/developers.md`, how to check a change on the host, get it in the container, run a real
  calculation and compare its structures. It also says to build the package from a clean tree:
  a `build/` directory left by an earlier build is reused, and ships a module deleted since
- `mhcbi --version`, which reports the version from the one place it is written
- `test/test_harness.py`, checks on the test harness itself. `source/tester.sh` calls no
  external program, so a whole run is fabricated from empty files in the shape a real run
  leaves behind, with MOPAC's banner written into the outputs. Three of its four checks
  fail against the previous `tester.sh`, which is what they were written to catch
- `docs/adr/0013-the-installation-layout.md`, closing open question 24. The Python package
  installs the Python and nothing else; `./init.sh` is kept and keeps working, and the
  release in which it is gone is 3.0.0. Three host directories keep fixed meanings, a
  project's work is written outside the clone and outside the installation, configuration
  is one JSON file for each user, and the container is optional and encouraged with results
  written to the host. Part of this layout was already implemented in
  `BindingInteraction/mhcbi.py` while the question was recorded as open
- `BindingInteraction/validate.py` and `test/test_structural.py`, the structural checks of
  ADR 0011 written as something runnable. Three checks kept apart: one run is internally
  consistent, which needs no reference and so survives the replacement of the reference
  sets; a run compared with a reference set on composition; and the three coordinate forms,
  their field counts, the segment identifier and the partial charges. They need no external
  program and no third-party package. The suite runs against the committed data, and the
  module takes any run directory from the command line

### Removed

- **Files that nothing uses** (ADR 0006, Revision 1): `source/script_H_charges_aux.sh`,
  `source/dowser.tcl`, `BindingInteraction/organizer-sh`, and the Python modules
  `BI_module.py`, `settings.py`, `frontdesk.py` and `compiler.py`. They are in the tag `v2.1.0`
- `config_path` and `requirements.txt`. The installation is `./init.sh` and `pyproject.toml`
- The commented code of `source/dowser_beta.tcl`, 924 lines before and 533 after. The commands
  that it gives to VMD and Dowser are the same

### Changed

- **Stage 1 runs its first Python**: `part3.sh` converts the optimised archive to PDB with
  `BindingInteraction/structure.py`, in place of `source/arc_to_pdb.sh`, which is removed. The
  file it writes is identical, compared on both real runs and on the archive of 2020.
  `python3` is now needed where the pipeline runs
- **The reference structures of `test/si_short` and `test/si_straight` are those of the current
  pipeline**, 9 PDB files in each folder. The 2020 files are in the tags `v2.0.0` and `v2.1.0`.
  P06 of the short set now holds the residue that the mutation list names. The GAMESS input
  files are not replaced, because the current runs produce none: they still describe the 2020
  structures
- **The Open Babel 2 branches are removed** from `source/dowser_loops_script.sh` and
  `source/script_dow_to_mopac.sh`. They were untested, and Open Babel 3 is required
- The e-mail addresses are removed from 71 files, and paths with a user name are removed.
  The author's name stays
- **The installation of the Python is in the README**, under "Installing the Python command
  `mhcbi`". A user had to read `test/README.md`, which is the document about the tests; that
  file now describes only how to run them
- **`./init.sh` does not modify the clone.** It copies eight scripts to the root instead of
  moving them, and git ignores the copies, so `git pull` and `pytest` work where it ran.
  `./clean.sh` removes the copies. After `git pull`, run `./init.sh` again to renew them
- `mhcbi configure` ends with the commands that run the project
- The Ubuntu 20.04 virtual machine of the 2020 release is removed from the README. Its link is
  unreachable, and the image of `docker/` replaces it
- **The pipeline test works outside the installation**, in `~/mhcbi-test` or in the directory
  given in `MHCBI_TEST`. It worked in `test/workdir_test` and left files beside the scripts.
  `test/test_pipeline_test.py` checks where it writes and that results are deleted only after
  a yes, with stand-ins for the calculations
- **`mhcbi configure` creates a project in the results directory**, so nothing is moved after
  a run. The directory comes from `--results`, then `MHCBI_RESULTS`, then the recorded one.
  `--work` is removed. `docker/README.md` mounts the results directory and states it in
  `MHCBI_RESULTS`; a container created before has to be created again
- **`mhcbi configure` does not touch an existing project**, unless `--update` is given. It
  replaced the substitution list of the user, `mutations/listm.log`, with the example.
  `--update` renews the scripts and paths and keeps the list and the results
- **The configuration of `mhcbi` belongs to the user, not to the project** (ADR 0013). The
  program paths and the results directory are recorded once in `~/.config/mhcbi.json`, so the
  next project does not ask for them. Paths under the home directory are written with `~`, so
  the file does not show the user name. `--results` is new and refuses a directory inside the
  clone. `mhcbi.json` in each project and `mhcbi check --project` are removed
- **`mhcbi` finds the programs under the names they are installed with.** It looked on `PATH`
  for `propka` and `babel`, while PROPKA 3 installs `propka3` and Open Babel 3 installs
  `obabel`. It now looks for those first, and for MOPAC and Chimera also where the image of
  `docker/` holds them. In the container, `mhcbi check` needs no path
- `mhcbi configure` run from a plain `pip install` ended in a traceback, because the pipeline
  scripts are only in the clone. It now says so, says what to do, and creates nothing
- The licence is stated as AGPL-3.0-or-later. The 2.1.0 records said AGPL-3.0 without saying
  whether later versions apply
- The records of 2026-12-26 are audited and corrected. In `test/structural-comparison.md`,
  the additional hydrogen of the short test is in noW only, not in P02. In
  `test/mopac2016/README.md`, the energy difference is no longer explained by a different
  local minimum, because the calculation is a single point. The two archive reports carry a
  dated correction
- The three test files no longer insert the repository root into `sys.path`. They import
  the installed package, so the suite runs from any directory
- **The test harness counted the failures among the passes.** `source/tester.sh` searched
  its outputs for `NORMALLY`, which is also inside `ABNORMALLY`, so a job that ended
  abnormally was counted once as passed and once as failed. It now searches for
  `ENDED NORMALLY`, which matches the one banner and cannot match the other
- **A job passes only when it also wrote its archive.** MOPAC prints the normal banner when it
  refuses a geometry, and then writes no `.arc`; `source/tester.sh` counted that as passed. A
  job that stopped in the middle was not counted at all. Both are now failures, and every job
  is listed by name with its verdict
- **Stage 3 reported a complete run as incomplete.** It compared the number of substituted
  structures with the number of final PDB files. Each structure yields three files, the
  complex, the receptor and the ligand, so the two counts could never be equal and every
  run reported incomplete, including the runs of 2020
- **The test runner no longer destroys the results of the other variant.**
  `test/test_mhcbi.sh` removed the whole of `workdir_test` before asking which test to run,
  although each variant keeps its results in a folder of its own. That is how the short
  test results were lost on 2026-12-25. It now removes only the chosen variant's folder,
  and asks first
- **A project without GAMESS no longer carries the DFTB3 parameters.** `mhcbi configure`
  copied `misc/` into every project, 76.7 MB in 226 files, which only the FMO stage in
  GAMESS reads. The copy is now made when GAMESS is configured and skipped when it is not.
  Configuring GAMESS later copies it, because `configure` is repeatable. `conf.sh` and
  `test/test_mhcbi.sh` follow the same rule, so the folder of a short test starts with 1 MB
  instead of 79 MB
- **The archive evidence carries two optimisation marks, not one.**
  `test/mopac2016/1BX2_P11_2A.arc` marks 79 of its 6225 atoms `+1`, the atoms selected by
  the `OPT(...)` keyword line, and the remaining 6146 `+0`. Three documents stated that
  every coordinate carries `+0` and that the `+1` form does not appear in the archive. The
  marks record which atoms the published calculation was free to move, so they are part of
  what the evidence records. Corrected in `docs/archive/project-state-2.0.0.md`,
  `test/mopac2016/README.md` and `docs/adr/0004-input-validation-and-no-shell.md`. The
  field count is twelve either way, so no conclusion drawn from it changes
- `test/mopac2016/README.md` no longer describes a tolerance to be established. The
  measurement is recorded and open question 22 was closed without one; see
  `docs/adr/0011-validation-is-structural-not-numerical.md`
- The documentation in `docs/` that describes the 2020 environment now says so. One line at
  the top of `Manual_MHCBI.txt`, `Manual_MHCBI.html`, `Install_documentation.txt`,
  `Install_documentation.html`, `Requirements.txt`, `Requirements.html` and `README.md`
  names the release each describes and points at the repository README and
  `docker/README.md` for the current environment. The Requirements files name PROPKA 3.1
  and a MOPAC build with CUDA libraries, and `docs/README.md` sends a new reader to them
  first
- `docs/adr/0010-propka-version-and-the-protonation-of-his-p-12.md` carries a dated
  Revision 1. Its statements about comparing energies with 2020 were written while open
  question 22 was still open and are superseded by
  `docs/adr/0011-validation-is-structural-not-numerical.md`

## [2.1.0] - 2026-12-26

**The pipeline runs again.** The software stack it was written against is gone: the
MOPAC2016 licence lapsed around 2021-04-29 and the other four programs have moved on by
several major versions. This release rebuilds the environment, fixes the one regression
that the change of versions introduced, and shows that the structures the pipeline builds
still match the published method.

Nothing here changes how the pipeline is invoked.

### Added

- `docs/project-state.md`, recording where the project stands, the decisions in force and
  the plan, so that the repository alone is enough to resume work
- Architecture decision records in `docs/adr/`, numbered 0001 to 0012
- `THIRD-PARTY`, recording the origin, citation and licence status of components that are
  not the work of this project: the VMD Dowser plugin files and the DFTB3 3OB parameter set
- `docker/`, a Dockerfile and instructions for an image with the five required external programs: MOPAC 23.2.6, VMD 1.9.3 with Dowser, UCSF Chimera 1.20, Open Babel 3.1.1 and PROPKA 3.5.1. It is built locally and not distributed
- `docs/archive/project-state-2.0.0.md`, a findings report recording what 2.0.0 was: the
  environment that last worked, program versions, file formats as actually used, the
  reference calculation and its numbers, and measurements of the code
- `test/mopac2016/`, frozen archive evidence from the last MOPAC2016 runs of April 2020:
  the input, the archive output and the MOPAC-written PDB, with a README recording their
  provenance and the reference heat of formation. Nothing in that folder is run or
  regenerated

- `BindingInteraction/structure.py` and `BindingInteraction/mhcbi.py`, groundwork for the
  Python rewrite. They are present in this release but **nothing in the pipeline calls
  them**; they are released in 2.2.0, where something does. `structure.py` reads and writes
  the three coordinate forms and was validated by round trip on 23 files and 42,411 atoms;
  `mhcbi.py` writes the legacy `paths.out` and `pro_paths.out` and probes the five programs

### Verified

- **Both test systems run end to end and reproduce the 2020 structures.** The short test
  (1BX2, MHC class II) and the straight test (3OXS, MHC class I), 19 checks each, 3
  complexes, 3 receptors and 3 ligands each. Every structure of the straight test, and the
  noW and P02 structures of the short test, have heavy-atom compositions identical to the
  reference sets; hydrogens differ by at most two; complex = receptor + ligand is exact for
  every element. The structural criteria of ADR 0001 are met. See
  `test/structural-comparison.md`
- **The protonation differs in one place.** PROPKA 3.5.1 protonates HIS 12 of the short
  test's peptide where PROPKA 3.1 did not. See
  `docs/adr/0010-propka-version-and-the-protonation-of-his-p-12.md`

### Changed in the plan

- **Validation is structural, not numerical.** Comparing energies across a change of
  program generation mixes two parameterisations and cannot be given a meaning: the same
  complex differs by 30 and 165 kcal/mol between the 2020 and 2026 geometries, while the
  identical geometry differs by 0.164 per cent between the two MOPAC versions. The test now
  checks that the pipeline builds the molecules the manual describes and that the
  composition matches the reference. See
  `docs/adr/0011-validation-is-structural-not-numerical.md` and
  `test/structural-comparison.md`

### Fixed

- **The substitutions produced nothing, and could have named the wrong residues.** Open
  Babel 3 relabels the chains and renumbers the residues of a joined molecule, so the
  peptide lost chain P and its numbering when the Dowser waters were merged. Open Babel 2,
  used until 2020, preserved both. `source/restore_residue_ids.sh` restores them after the
  join. See `docs/adr/0009-restore-identifiers-after-the-open-babel-join.md`

### Changed

- **Licence changed from GPL-3.0 to AGPL-3.0.** Components that are not the work of this
  project are recorded in `THIRD-PARTY` and are not covered by it
- `THIRD-PARTY` and ADR 0008 corrected: `source/dowser.tcl` and `source/dowser_beta.tcl` come from the VMD Dowser plugin, under the University of Illinois Open Source License. The licence text is now included
- ADR 0001 revised: the MOPAC2016 licence lapsed around 2021-04-29, so the project moves to
  the open-source MOPAC and the archived outputs become the numerical reference
- ADR 0004 revised: the field-counting risk was overstated. Measurement shows comfortable
  headroom, and the item moves to the Future list
- ADR 0006 revised: eight scripts previously called unreachable are maintainer tools, kept

## [2.0.0] - 2026-12-24

The state of the pipeline as described in the README before the 2026 upgrade, tagged
`v2.0.0` so that later work can be compared against it. No code was changed to produce this
tag; it records a state that already existed.

Applications of this pipeline are published in:

- Ortiz-Mahecha, C.A., Bohorquez, H.J., Agudelo, W.A., Patarroyo, M.A., Patarroyo, M.E. and
  Suarez, C.F. "Assessing peptide binding to MHC II: An accurate semi-empirical quantum
  mechanics-based proposal." Journal of Chemical Information and Modeling, 2019, 59(12),
  5148-5160. DOI: 10.1021/acs.jcim.9b00672
- Ortiz-Mahecha, C.A., Agudelo, W.A., Patarroyo, M.A., Patarroyo, M.E. and Suarez, C.F.
  "MHCBI: a pipeline for calculating peptide-MHC binding energy using semi-empirical
  quantum mechanical methods with explicit/implicit solvent models." Briefings in
  Bioinformatics, 2021, 1-8. DOI: 10.1093/bib/bbab171
