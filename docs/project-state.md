# MHCBI project state

Date: 2026-12-28
Checkpoint: 2.2.0 is released and tagged `v2.2.0`. This file holds the decisions in force
and the Part I steps. What each finished cycle was is in `docs/archive/`.

## How to resume

Read the three reports in `docs/archive/` first, oldest to newest: `project-state-2.0.0.md`
for the environment that last worked and the measurements of the code,
`project-state-2.1.0.md` for the return to current software, and `project-state-2.2.0.md`
for what the pipeline became maintainable with. Then this file, then the decision records
in `docs/adr/`. The plan and the open questions are below.

To change the code, see `developers.md`.

## Where we are

**2.2.0 is released.** Installation and configuration are the `mhcbi` command, a project's
results live outside the code, the test harness can fail, the reference sets are structures
of the current software, nothing dead is left in the repository, and stage 1 runs its first
Python module. The method is unchanged, and the shell entry points keep working. What the
cycle delivered, measured and left open is in `docs/archive/project-state-2.2.0.md`, with
the structural evidence in `test/structural-comparison.md`.

**What is next is below, under Future.** Two steps of Part I are deliberately not done: step
5, the quoting, is to be discussed again, because Python will replace many of those scripts;
step 7, the optimisation keywords, changes what is computed and so carries its own release,
after the logging.

The facts the remaining work is sized against, measured at 2.0.0: 57 scripts
in `source/`, of which 24 transform text only; 358 unquoted expansions and 29 shellcheck
errors; one script that does not parse; 18 code files unreachable from the real entry
points. That script and the unused files have since been removed (ADR 0006). The full
measurement is in `docs/archive/project-state-2.1.0.md`.

## Target

The next cycle is not scoped yet. The order of the work is in Future, below: the audit of
the Python code and its tests by concept comes first, so that the later conversions start
from a shared structure; then `mhcbi run` and `mhcbi test`; then a record of what each run
leaves behind, and the logging that makes the two silent faults visible. Step 7 follows the
logging.

Whatever the cycle contains, the shell entry points keep working. Python replacing the shell
is 3.0.0, because it breaks the commands the publications describe (ADR 0012, D34).

## The core of this project

The calculation of peptide-MHC binding energy by semi-empirical quantum mechanics, and its
scientific meaning. Tooling, packaging and security work serve that and must not dilute it.
Audited at every checkpoint.

### The two-step optimisation of stage 1

Stage 1 optimises a crystal structure in two steps, and the order is the method, not an
implementation detail. The published work describes this strategy and cites the original
methodology.

**Step one optimises the hydrogens against the crystallographic heavy atoms.** A crystal
structure gives reliable positions for the heavy atoms and no positions at all for the
hydrogens, which are added by the preceding step. In a biomolecule the hydrogens are about
half of all atoms, so this step places half the structure while the other half, the
experimentally determined half, is held fixed as the reference. It runs in implicit water,
`EPS=78.4` with `NSPA=122`, because the protonation and the hydrogen bonding that the
hydrogens form are what the solvent most affects.

**Step two re-optimises every atom, restrained to the result of step one.** The restraint
is `GEO_REF="SELF"`, and it keeps the structure near the geometry that step one produced.
The heavy atoms now relax using the already-optimised hydrogens as their reference, which
is like the reverse of step one, except that this step optimises every atom and not only
the heavy ones. Because half the structure is already consistent and the restraint
penalises movement away from it, the optimisation is smooth and local rather than a search
from a distant starting point. This step runs in gas phase.

The effect is visible in the cost. The two steps optimise the same number of atoms, yet
step two costs less than half as much per cycle, because it carries no solvation surface.
In the short test, 17 cycles at 8.6 seconds against 131 cycles at 3.7.

This two-step pattern is a general way of cleaning crystal structures, not something
specific to this pipeline, and it is the reason the stage produces a usable geometry without
a long unconstrained optimisation. Whether structure prediction changes the picture, by
supplying hydrogens and heavy atoms together, is an open question of the Future section and
not a reason to change the method now.

## Decisions

Decisions discharged by a finished cycle are recorded in that cycle's report in
`docs/archive/` and are not repeated here.

### Core and validation

| ID | Decision | ADR |
| --- | --- | --- |
| D1 | `test/si_short` and `test/si_straight` are the structural reference, since 2026-12-27 with structures of the current pipeline; `test/mopac2016/` is the numerical reference. Comparison is by content, not byte for byte | 0001 |
| D2 | Heavy atoms and residue counts are conserved end to end; only hydrogens may change, and only where PROPKA acted | 0001 |
| D3 | The Chimera rotamer path is the evidence that the published work reproduces. It must keep working | 0001, 0003 |
| D4 | The classic path is the **temporary** default. New methods are added as options; once validated one becomes default and the classic path becomes an archive option | 0003 |
| D15 | The project moves to the open-source MOPAC. The archived MOPAC2016 outputs in `test/mopac2016/` are the numerical reference for that move | 0001 |
| D16 | Formatting differences in PDB and in other programs' output are not failures. Only structural facts are; the numerical half of this is withdrawn by D33 | 0001, 0011 |
| D17 | The committed scripts must be reconciled with what produced the published results: BFGS for hydrogen optimisation, `1SCF` for partial optimisations | - |
| D21 | MOPAC partial charges are preserved wherever possible. They were discarded by the awk conversion; where MOPAC writes them, they are kept | - |
| D22 | The PDB segment-identifier column (`PROT`, columns 73-76) is handled everywhere, not only in `script_H_mut.sh`. 13-field files must not be silently dropped | - |

### Language and structure

| ID | Decision | ADR |
| --- | --- | --- |
| D5 | Python 3 for installation, configuration, checking and all new code. Bash retained for the science scripts | 0002 |
| D7 | One `mhcbi` command with subcommands replaces the eight install and configuration scripts | 0002 |
| D8 | The installer writes the existing `paths.out` and `pro_paths.out` unchanged, so nothing downstream changes | 0002 |

### Policy

| ID | Decision | ADR |
| --- | --- | --- |
| D11 | Input validation by allowlist, quoting and `set -u`. External programs invoked with argument lists, never through a shell | 0004 |
| D12 | A currently installable version of Chimera is used. The 2020 version (1.13.1) is unreachable and is not a target. The choice between Chimera and ChimeraX is pragmatic and recorded once tested | 0003 |
| D18 | A Dockerfile in the repository, built locally, not distributed. The host needs only Docker, git and disk space | 0007 |
| D19 | Stage 4, GAMESS and FMO, is out of scope for 2.1.0. The code is preserved unchanged | - |
| D20 | Ten scripts that the pipeline does not call are tools invoked by hand. They are kept, and documented in `docs/developers.md`. The unused files were deleted after 2.1.0 proved that the pipeline runs without them | 0006 |
| D24 | Facio is an engineering tool, not part of the science. It is replaceable and places no constraint on the design | - |
| D26 | The licence becomes AGPL-3.0, or any later version (`AGPL-3.0-or-later`). Third-party components are recorded in `THIRD-PARTY` and are not covered by it | 0008 |
| D27 | The Tcl file `dowser_beta.tcl`, and `dowser.tcl` until it was removed (D30), come from the VMD Dowser plugin, under the University of Illinois Open Source License. The Dowser program is separate and is cited; no licence statement accompanies it. Replacing it is a later goal | 0008 |
| D28 | Programming is delegated. Architecture, decisions and scientific judgement are not | - |
| D34 | 2.1.0 carries one claim, that the pipeline runs again, and changes nothing about how it is invoked. The layout, the Python modules in use and the replaced reference sets are 2.2.0; Python replacing the shell is 3.0.0 | 0012 |
| D33 | Validation is structural. The test checks that the pipeline builds the molecules the manual describes and that the composition matches the reference. Energies are not compared across program generations | 0011 |
| D35 | The structural check is three checks, not one: one run is internally consistent, a run against a reference set, and the coordinate formats. The first needs no reference and so survives the replacement of the reference sets. Only the second takes a reference directory | - |
| D36 | The Python package installs the Python and nothing else. `pip install`, and in time PyPI, delivers the modules and the `mhcbi` command; the shell pipeline is installed by `./init.sh` from a clone | 0013 |
| D37 | `./init.sh` is kept and keeps working. Every script it installs is reused. The release in which it is gone is 3.0.0 | 0013 |
| D38 | Three host directories: `~/mhcbi-docker` for the VMD and Chimera installers, `~/mhcbi-work` for the clone and the installation, and `~/mhcbi-results` for the projects, each created there directly. The names are defaults and not a rule. `docker run` mounts the last two and states the results directory in `MHCBI_RESULTS` | 0013 |
| D39 | A project's work is written outside the clone and outside the installation. Results are generated data and do not belong where code lives | 0013 |
| D40 | Configuration is one JSON file for each user, holding the five program paths and the default results directory, reconfigurable at any time. `paths.out` and `pro_paths.out` are still generated into the project in the legacy format | 0013 |
| D41 | The container is optional and encouraged. Results are written to the host so that they survive it; a test is the exception | 0013 |
| D42 | The Python grows beside the shell and takes functions from it one at a time. Shell is converted where there is a reason, and left alone where there is not | 0013 |
| D43 | The DFTB3 3OB parameter set is copied into a project only when GAMESS is configured. Only the FMO stage reads it, and it is 76.7 MB against 12 to 48 MB of results | 0013 |
| D44 | A MOPAC step is counted as passed when it prints `ENDED NORMALLY` and writes its `.arc`. The bare word `NORMALLY` is also inside `ABNORMALLY`, so searching for it counted every abnormal ending among the passes as well. MOPAC prints the same banner when it refuses a geometry, so the banner is not sufficient | - |
| D45 | `tester.sh` is tested against a fabricated run rather than a calculated one. It calls no external program, so a run can be built from empty files in the right shape. A complete calculation costs hours; the fabricated one costs a tenth of a second | - |
| D46 | Packaging is `pyproject.toml` with setuptools. `setup.py` and `setup.cfg` are removed: they declared version 1.0.1, a universal Python 2 and 3 wheel, and an entry point of their own, and two packaging files that disagree is a trap. The installed command is `mhcbi` | - |
| D32 | PROPKA 3.5.1 is used, and its protonation assignment is accepted where it differs from PROPKA 3.1. The difference is documented, not removed. Reproducing a published number exactly requires PROPKA 3.1 | 0010 |
| D31 | The chain identifiers and residue numbers are restored after the Open Babel join, by `source/restore_residue_ids.sh`. Open Babel 3 rewrites both, which breaks the substitutions without reporting an error | 0009 |

## Plan

The Part I steps. Every step stays in this list, and a ticked one is finished. All of them
are done except 5 and 7, which are moved to later releases.

- [x] 1. `mhcbi` installer in Python 3, to the layout of ADR 0013: does not modify the
      clone, repeatable, writes the existing `paths.out` and `pro_paths.out` unchanged, and
      stands beside `./init.sh` rather than in place of it. The test working directory moves
      outside the clone; results go to the user's results directory in step 11. Done: the
      programs are found under their installed names, and a plain `pip install` says that the
      clone is needed; configuration is one JSON file for each user (D40); the test works in
      `~/mhcbi-test`. Confirmed on 2026-12-27 with a real short test in the container: 19 jobs
      passed, 0 failed, 9 final structures
- [x] 2. `mhcbi check`: reports each of the five required programs as found or missing, with
      version. It finds the installed names, and the paths of the image
- [x] 3. Offline tests: `BindingInteraction/validate.py` and `test/test_structural.py`.
      Heavy atoms and residues conserved, complex = receptor + ligand, the substitution
      applied where the mutation list names it, and the three coordinate forms
- [x] 4. `structure.py` plus one converted script. The module handles the 9, 12 and 13 field
      forms, the `PROT` segment identifier (D22) and the partial charges (D21), and
      `validate.py` reads through it. Done: `part3.sh` runs it in place of `arc_to_pdb.sh`,
      which is removed. Confirmed on 2026-12-28 with a real short test in the container:
      19 jobs passed, 0 failed, the composition matches the reference set, and the file it
      wrote is identical to the one the former script wrote
- [ ] 5. Quoting and `set -u` across the remaining Bash; validation lives in Python.
      **Decided 2026-12-28: no longer a step of its own.** Python will delete many of these
      scripts, so quoting them would be work removed again. Each release quotes what it keeps,
      and the remainder belongs to the release that retires the shell
- [x] 6. Licence change to AGPL-3.0, `THIRD-PARTY`, and the packaging minimum:
      `pyproject.toml`, one version number
- [ ] 7. Reconcile the scripts with actual practice: BFGS for hydrogen optimisation, `1SCF`
      for partial optimisations (D17). **Not in 2.2.0**: it changes what is computed, so it
      has its own release, after the logging
- [x] 8. Measure the tolerance against the archived MOPAC2016 results. Closed in 2.1.0 without
      a tolerance (ADR 0011)
- [x] 9. Delete the broken and unreachable files (ADR 0006, Revision 1). Done: 9 files, with
      `source/dowser.tcl` and the lines that copied it (D30), `config_path` and
      `requirements.txt`. `configure` and `Makefile` stay for now.
      The commented code of `source/dowser_beta.tcl` is removed. The tools run by hand are
      listed in `docs/developers.md`. Confirmed on 2026-12-28 with a real short test in the
      container: 19 jobs passed, 0 failed, and the composition matches the reference set
- [x] 9a. Checkpoint: focus audit, documentation, project state. Done 2026-12-28: no result
      changed in the cycle; the installation of the Python moved from the test document to
      the README; `mhcbi --version` added; the package is built from a clean tree, because a
      stale `build/` ships a module deleted since. 2.2.0 released and tagged
- [x] 10. Say which release the old documentation describes: one line at the top of
      `docs/Manual_MHCBI.txt`, `docs/Manual_MHCBI.html`, `docs/Install_documentation.txt`,
      `docs/Install_documentation.html`, `docs/Requirements.txt`, `docs/Requirements.html`
      and `docs/README.md`. Seven files, not four: the Requirements pair names PROPKA 3.1
      and a MOPAC build with CUDA libraries, and `docs/README.md` sends readers there
      first
- [x] 11. The results directory, as ADR 0013 requires. Done: every route copies the DFTB3
      parameters, 76.7 MB against 12 to 48 MB of results, only when GAMESS is configured
      (D43). `mhcbi configure` creates a project in the results directory, which
      `docker/README.md` mounts (D38), and does not touch an existing one without `--update`.
      Confirmed on 2026-12-27 in a container created with the new command. The copies of the
      pipeline's own scripts, 0.65 MB, stay until 3.0.0, when Python replaces those scripts
- [x] 12. The test harness must be able to fail. Done: abnormal endings are no longer counted
      as passes, stage 3 no longer reports a complete run as incomplete, and
      `test_mhcbi.sh` removes only the chosen variant, after asking. A job passes only
      with its `.arc`, because MOPAC prints `JOB ENDED NORMALLY` even when it refuses the
      geometry (D44)
- [x] 13. Replace `test/si_short` and `test/si_straight` with the structures of the current
      runs, justified by `test/structural-comparison.md`. The 2026 runs produced no `.inp`, so
      this replaces the 9 `.pdb` in each folder but not the 9 GAMESS FMO `.inp`, which were
      built from the 2020 structures. After it the two no longer describe the same
      structures, and `test/README.md` says so
- [x] 14. Remove e-mail addresses and personal information from every script header, and
      remove the Open Babel 2 branches, which are untested and unsupported. The author's name stays

## Open questions

The numbers are stable identifiers. Open:

1. **28.** Which PDB form Facio consumed. Low importance: Facio is an engineering tool and
   replaceable (D24).

Closed:

- **24.** The installation layout. Closed 2026-12-26 by ADR 0013 and D36 to D42.

## Future

### First task after the release, small and not urgent

- Name the two pipeline options formally once a second implementation exists

### First for the next release

- Audit the Python code and its tests by concept: one module for each kind of work, such as the
  conversion of formats, and one test file for each kind of behaviour, instead of one program
  or one test for each script
- `mhcbi run --name project` runs a project from any folder, and `mhcbi test --name test` runs
  the test under a name and in a directory of the user's choice. Today a project is started by
  hand from its folder, and the test always works in one place
- `mhcbi` obtains the clone by itself after a plain `pip install`, as ADR 0013 describes. Until
  then it stops with a message that says what to do
- A record of each run: energies, program versions, charges, timings and the substitution list
- Centralised logging and debugging. Today every script prints its own messages. With it, a
  run stops when Chimera substitutes nothing or when the join of the waters doubles the
  structure. Today both are silent, and only `BindingInteraction.validate` finds them
- Step 7, after the logging
- Discuss, then remove: `configure` and `Makefile`, the installation route of 2019, and the window
  functions of `source/dowser_beta.tcl`, which text mode never calls
- Convert the remaining text-transforming scripts to Python, one per commit

### The science path, planned 2026-12-28

A plan for the pipeline itself, not for the code around it. The order is settled; which
release each part lands in is not, and depends on a pending revision of ADR 0012.

1. **A predicted complex as an alternative starting structure**, for systems with no crystal.
   Boltz-2, structure only: its affinity prediction was trained on small drug-like molecules,
   while the ligand here is a peptide, and the binding energy comes from the quantum
   chemistry anyway. Conversion from mmCIF with a library that preserves chain identifiers and
   residue numbers, never with Open Babel (ADR 0009). An acceptance gate on confidence,
   composition and chain integrity before anything downstream runs.
2. **A substitution option that needs no licence**, beside the Chimera rotamer swap: a
   side-chain packer, with the classic path staying the default (D4). The bar is low, because
   the 2 A sphere optimisation follows.
3. **Register awareness for MHC class II.** The groove is open at both ends, so only a
   nine-residue core sits inside and its position has to be inferred. A predicted class II
   complex can carry a plausible but wrong register, and a substitution at an anchor may move
   the preferred core, in which case the binding energy answers a conditional question.
4. **Triage before the quantum chemistry**, to choose which variants are worth computing. The
   first use is a cross-check against variants already computed, not a filter.
5. **Water placement without Dowser**, which is the only reason VMD and the Tcl layer are
   still required.

How each of the first three is accepted: the same variants through both routes, structures
compared first, then the binding energies, and for predicted structures the ranking before the
absolute values. A model trained on the computed binding energies would be a separate package,
not part of this pipeline.

### Core and science

- Stage 4, GAMESS and FMO. Preserved unchanged in 2.1.0, reviewed later. It was already
  unconfigured at 2.0.0 and its difficulty is unchanged, so nothing is lost by deferring it
- Replacing Facio with an open-source fragmentation tool. Facio is an engineering step, not
  science, so replacing it does not affect results (D24)
- Replacing Dowser, which would also retire VMD and the last Tcl in the pipeline. A change of
  what is computed, so it carries its own release whichever route is taken
- A model trained on the binding energies this pipeline produces. It belongs in a package of
  its own, as the other repositories of this workflow are
- Whether machine-learned affinity and semi-empirical binding energy should be compared, and
  what that comparison would mean. Partly answered by the cross-check of the science path
  above; the fast score is used for triage, never as a result

### Engineering and packaging

- Per-project configuration of which external programs a project uses, such as another
  MOPAC version or another protonation program. It becomes worth a mechanism when there is
  a second choice to make; see ADR 0013

### Documentation

- Developer documentation on security, modularity, extensibility and scaling. Today
  `docs/developers.md` covers the workflow, and those subjects are in `docker/README.md` and
  the decision records, with nothing pointing there
- Add the reference for the two-step optimisation of stage 1. The published work cites the
  original methodology; the citation is not recorded here yet

### Engineering

- CI on Python 3.11 through 3.14, which is what keeps the version range honest
- Hashed lock file
- Mutation testing of the new Python code

### Hardening

- Column-based parsing everywhere. Measured headroom at 2.0.0 is comfortable, so this is
  not urgent. Two real cases remain: a `.mop` with `+1` restraint flags has 12 fields
  rather than 9, and a MOPAC `PDBOUT` file has 13 rather than 12. See ADR 0004
- Pipeline on the host with only the chemistry in the container, through wrapper scripts
  that need no pipeline change. See ADR 0007
- Resource limits and explicit error messages on malformed input
