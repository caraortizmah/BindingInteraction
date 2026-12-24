# MHCBI project state

Date: 2026-12-24
Checkpoint: step 0 (documentation skeleton), revised with archive evidence. No code change
yet.

## How to resume

Read this file, then `.notes/restart.md`, then `.notes/plan.md`.
A new conversation starts with: "Read `.notes/restart.md` and follow it."

## Where we are

The repository is the state released as 2.0.0 and tagged `v2.0.0` on 2026-12-24. No code
has been changed in this collaboration yet.

**What 2.0.0 was, in detail, is recorded in `docs/archive/project-state-2.0.0.md`.** That
report holds the environment that last worked, the versions, the file formats as actually
used, the reference calculation and its numbers, and the measurements of the code. Read it
before changing anything. The tag `v2.0.0` includes that report and `test/mopac2016/`.

The decisive fact: **the MOPAC2016 licence lapsed around 29 April 2021**, so the program
that produced the published numbers can no longer run. The project moves to the open-source
MOPAC, and the archive evidence frozen in `test/mopac2016/` is the numerical reference. See
ADR 0001.

The pipeline has not been run for about five years. None of the six external programs it
drives (MOPAC, VMD with Dowser, Open Babel, UCSF Chimera, PROPKA, GAMESS) is installed on
any available machine, so the pipeline cannot currently be executed end to end. This is
the main obstacle, and it is a prerequisite for the goal rather than a later chore.

What is known about the current state, established by reading and linting the repository:

- 57 scripts in `source/`. 24 of them transform text only (awk and sed) and need no
  external program; 33 drive an external program.
- The installation procedure modifies the git clone itself. `init.sh` moves `install.sh`
  and `clean.sh` out of `BindingInteraction/` into the repository root, and `install.sh`
  moves five more. Running `init.sh` twice fails. `clean.sh` exists to undo it.
- shellcheck 0.12 reports 872 findings across all scripts: 29 errors, 215 warnings,
  483 informational, 145 style. The dominant patterns are 358 unquoted expansions,
  106 unchecked `cd`, 76 `let`, 48 backticks and 24 loops over `ls` output.
- Every external program path is read from `pro_paths.out` with `grep | cut` and then
  expanded unquoted as a command word. A path containing a space or a semicolon changes
  what is executed.
- `source/script_H_charges_aux.sh` does not parse (syntax error at line 152).
- 18 code files are unreachable from the real entry points. See ADR 0006.
- The archive evidence from the last MOPAC2016 runs is frozen in `test/mopac2016/`.
- The committed scripts do not reflect what actually produced the published results. BFGS
  was used for hydrogen optimisation and `1SCF` for the partial optimisations; those
  refinements were never written back into the scripts. Reconciling them is work for 2.1.0.
- The repository disagreed with itself about its version: README said 2.0.0, `setup.py`
  said 1.0.1, the Python docstrings said 1.0.1. Settled by ADR 0005.

## Target

The pipeline runs end to end on a current Linux with Python 3.11 to 3.14, producing the
same results as before, with the same user-facing commands. Minimal changes only. This
phase is an upgrade, not a redesign.

## The core of this project

The calculation of peptide-MHC binding energy by semi-empirical quantum mechanics, and its
scientific meaning. Tooling, packaging and security work serve that and must not dilute it.
Audited at every checkpoint.

## Decisions

### Core and validation

| ID | Decision | ADR |
| --- | --- | --- |
| D1 | `test/si_short` and `test/si_straight` are the structural reference; `test/mopac2016/` is the numerical reference. Comparison is by content, not byte for byte | 0001 |
| D2 | Heavy atoms and residue counts are conserved end to end; only hydrogens may change, and only where PROPKA acted | 0001 |
| D3 | The Chimera rotamer path is the evidence that the published work reproduces. It must keep working | 0001, 0003 |
| D4 | The classic path is the **temporary** default. New methods are added as options; once validated one becomes default and the classic path becomes an archive option | 0003 |
| D15 | The project moves to the open-source MOPAC. The archived MOPAC2016 outputs in `test/mopac2016/` are the numerical reference for that move | 0001 |
| D16 | Formatting differences in PDB and in other programs' output are not failures. Only structural facts and numbers within tolerance are | 0001 |
| D17 | The committed scripts must be reconciled with what produced the published results: BFGS for hydrogen optimisation, `1SCF` for partial optimisations | - |
| D21 | MOPAC partial charges are preserved wherever possible. They were discarded by the awk conversion; where MOPAC writes them, they are kept | - |
| D22 | The PDB segment-identifier column (`PROT`, columns 73-76) is handled everywhere, not only in `script_H_mut.sh`. 13-field files must not be silently dropped | - |

### Language and structure

| ID | Decision | ADR |
| --- | --- | --- |
| D5 | Python 3 for installation, configuration, checking and all new code. Bash retained for the science scripts | 0002 |
| D7 | One `mhcbi` command with subcommands replaces the eight install and configuration scripts | 0002 |
| D8 | The installer writes the existing `paths.out` and `pro_paths.out` unchanged, so nothing downstream changes | 0002 |
| D9 | One Python module owns the structure file format; one script converted in this phase as proof | 0002 |
| D10 | The repository's own Python modules are dead and are removed | 0006 |

### Policy

| ID | Decision | ADR |
| --- | --- | --- |
| D11 | Input validation by allowlist, quoting and `set -u`. External programs invoked with argument lists, never through a shell | 0004 |
| D12 | A currently installable version of Chimera is used. The 2020 version (1.13.1) is unreachable and is not a target. The choice between Chimera and ChimeraX is pragmatic and recorded once tested | 0003 |
| D13 | `v2.0.0` tags the legacy state. This phase lands as 2.1.0 | 0005 |
| D14 | The requirement checker is named `mhcbi check` | 0002 |
| D18 | A Dockerfile in the repository, built locally, not distributed. The host needs only Docker, git and disk space | 0007 |
| D19 | Stage 4, GAMESS and FMO, is out of scope for 2.1.0. The code is preserved unchanged | - |
| D20 | The eight unreachable Bash scripts are tools invoked by hand. They are kept and documented. The broken and unreachable files are deleted only after 2.1.0 proves the pipeline runs without them | 0006 |
| D23 | The plan is split into Part I, work needing no external software, and Part II, work needing the chemistry programs in Docker | - |
| D24 | Facio is an engineering tool, not part of the science. It is replaceable and places no constraint on the design | - |
| D25 | The VMD version used in 2020 is unreachable. The project proceeds with a current version and treats any difference as upgrade work | - |

## Plan

Split in two parts (D23). Part I needs no chemistry software. Part II needs the programs in
Docker and gates everything numerical.

### Part I - no external software required

- [x] 0. Documentation skeleton: project state, ADRs, CHANGELOG, private notes, the 2.0.0
      findings report, and the frozen archive evidence in `test/mopac2016/`
- [ ] 1. `mhcbi` installer in Python 3: does not modify the clone, repeatable, writes the
      existing `paths.out` and `pro_paths.out` unchanged
- [ ] 2. `mhcbi check`: reports each of the five required programs as found or missing, with
      version. Remove the nine broken and unreachable files per ADR 0006
- [ ] 3. Offline tests on the 24 text-only scripts: heavy atoms and residues conserved,
      complex = receptor + ligand, column formats, and the three file formats in
      `test/mopac2016/`
- [ ] 4. `structure.py` plus one converted script. **Implemented directly, not by the assistant.**
      It must handle the 9, 12 and 13 field forms, the `PROT` segment identifier (D22) and
      preserve partial charges (D21)
- [ ] 5. Quoting and `set -u` across the remaining Bash; validation lives in Python
- [ ] 6. Packaging minimum: `pyproject.toml`, one version number, unreachable Python removed

### Part II - requires the chemistry software

- [ ] 7. Dockerfile with the five required programs: MOPAC (open source), Open Babel 3,
      VMD with Dowser, Chimera, PROPKA. GAMESS excluded (D19)
- [ ] 8. First end-to-end run of the short test. Compare structurally against
      `test/si_short`. Expect the same PROPKA warnings as the 2020 run, not a clean run
- [ ] 9. Run `test/mopac2016/1BX2_P11_2A.mop` under the open-source MOPAC and compare
      against the archived `.arc`. **Decide the tolerance from the measured difference.**
      This closes open question 22 and revises ADR 0001
- [ ] 10. Verify the Open Babel 3 branch of `script_dow_to_mopac.sh` and
      `dowser_loops_script.sh`, which has never run in a successful pipeline
- [ ] 11. Reconcile the scripts with actual practice: BFGS for hydrogen optimisation,
      `1SCF` for partial optimisations (D17)
- [ ] 12. Checkpoint: focus audit, documentation, project state. Release 2.1.0

Order matters inside each part. Tests before the quoting sweep, because 358 unquoted
expansions cannot be changed safely without something that proves the output is unchanged.
The tolerance before any claim of validation.

## Open questions

See `.notes/questions.md`. Open:

1. **22.** The tolerance for numerical comparison against the archived MOPAC2016 results.
   Needs a running open-source MOPAC. Blocks any claim of validation. Step 9.
2. **24.** The exact default installation path for 2.1.0.
3. **28.** Which PDB form Facio consumed. Low importance: Facio is an engineering tool and
   replaceable (D24).

## Future

### First task after the release, small and not urgent

- Standard installation directory instead of the current folder-based layout
- Name the two pipeline options formally once a second implementation exists

### First for the next release

- Centralised logging and debugging. Today every script prints its own messages
- Convert the remaining text-transforming scripts to Python, one per commit

### Core and science

- Stage 4, GAMESS and FMO. Preserved unchanged in 2.1.0, reviewed later. It was already
  unconfigured at 2.0.0 and its difficulty is unchanged, so nothing is lost by deferring it
- Replacing Facio with an open-source fragmentation tool. Facio is an engineering step, not
  science, so replacing it does not affect results (D24)
- Structure prediction (Boltz, ESM) as an alternative source of structures, added as an
  option beside the crystal-structure path, never replacing it until reproduced
- Replacing the Chimera rotamer swap with predicted structures per sequence, which would
  retire the last Python 2.7 dependency. A scientific change, not a technical one
- Whether machine-learned affinity and semi-empirical binding energy should be compared,
  and what that comparison would mean

### Engineering

- CI on Python 3.11 through 3.14, which is what keeps the version range honest
- Replace `setup.py` with `pyproject.toml` fully, hashed lock file
- Mutation testing of the new Python code
- Fix the `Makefile` (the `script` target is indented with spaces) or remove it
- `MANIFIEST.in` is misspelled and therefore ignored by setuptools

### Hardening

- Column-based parsing everywhere. Measured headroom at 2.0.0 is comfortable, so this is
  not urgent. Two real cases remain: a `.mop` with `+1` restraint flags has 12 fields
  rather than 9, and a MOPAC `PDBOUT` file has 13 rather than 12. See ADR 0004
- Pipeline on the host with only the chemistry in the container, through wrapper scripts
  that need no pipeline change. See ADR 0007
- Resource limits and explicit error messages on malformed input
