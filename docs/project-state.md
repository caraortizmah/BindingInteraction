# MHCBI project state

Date: 2026-12-24
Checkpoint: steps A1 to A3 complete. The external programs are installed in a Docker image, and the legacy short test runs end to end in it. One repair to the pipeline code, ADR 0009.

## How to resume

Read `docs/archive/project-state-2.0.0.md` first, then this file, then the decision records
in `docs/adr/`. The plan and the open questions are below.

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

The pipeline had not been run for about five years. The five required programs (MOPAC, VMD with Dowser, Open Babel, UCSF Chimera, PROPKA) are installed in a locally built Docker image since 2026-12-24. GAMESS is not installed, because stage 4 is out of scope (D19).

Since 2026-12-25 the legacy short test runs end to end in that image and produces the nine structures of the reference set `test/si_short`, and since 2026-12-26 the straight test does the same for `test/si_straight`. Both report 19 MOPAC jobs passed and none failed. The straight test's all-atom optimisation of 3100 atoms took 500 cycles and about twelve hours on one processor core. One regression had to be repaired to get there, recorded in ADR 0009: Open Babel 3 discards the chain identifiers and renumbers the residues when it joins the Dowser waters.

The structures were compared with the 2020 sets, by composition. Every structure of the straight test, and the noW and P02 structures of the short test, have heavy-atom compositions identical to the reference; hydrogens differ by at most two, from the protonation of ADR 0010; and complex = receptor + ligand is exact for every element. That is the evidence that the pipeline still builds the molecules the manual describes, and the justification for replacing the reference sets. See `test/structural-comparison.md`.

Energies are not compared with 2020. A geometry optimised by MOPAC2016 belongs to that program's energy surface, so a single point computed on it by MOPAC 23.2.6 mixes two parameterisations; ADR 0011 records the measurement and the decision. Binding energies are reported for the current software only.

An earlier comparison of the short test's structures with the 2020 set. Every heavy atom count is identical, the receptor is identical including its hydrogens, and complex = receptor + ligand holds exactly. One hydrogen differs, on HIS 12 of the peptide, because PROPKA 3.5.1 protonates it where PROPKA 3.1 did not. The structural criteria of ADR 0001 are therefore met for the short test, and the single deviation is traced to its cause and accepted in ADR 0010. The energies have not been compared; that is open question 22. Stage 4 has not been run, and is out of scope for 2.1.0.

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

### Core and validation

| ID | Decision | ADR |
| --- | --- | --- |
| D1 | `test/si_short` and `test/si_straight` are the structural reference; `test/mopac2016/` is the numerical reference. Comparison is by content, not byte for byte | 0001 |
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
| D23 | The plan is split into Phase A, which installs the chemistry programs in a locally built Docker image and runs the legacy pipeline unchanged, and Part I, the structural work that follows | - |
| D24 | Facio is an engineering tool, not part of the science. It is replaceable and places no constraint on the design | - |
| D25 | The VMD version used in 2020 is unreachable. The project proceeds with a current version and treats any difference as upgrade work | - |
| D26 | The licence becomes AGPL-3.0. Third-party components are recorded in `THIRD-PARTY` and are not covered by it | 0008 |
| D27 | The Tcl files `dowser.tcl` and `dowser_beta.tcl` come from the VMD Dowser plugin, under the University of Illinois Open Source License. The Dowser program is separate and is cited; no licence statement accompanies it. Replacing it is a later goal | 0008 |
| D28 | Programming is delegated. Architecture, decisions and scientific judgement are not | - |
| D29 | Get "from A to B" style first. The legacy scripts run unchanged in the container before anything is rewritten | - |
| D34 | 2.1.0 carries one claim, that the pipeline runs again, and changes nothing about how it is invoked. The layout, the Python modules in use and the replaced reference sets are 2.2.0; Python replacing the shell is 3.0.0 | 0012 |
| D33 | Validation is structural. The test checks that the pipeline builds the molecules the manual describes and that the composition matches the reference. Energies are not compared across program generations | 0011 |
| D32 | PROPKA 3.5.1 is used, and its protonation assignment is accepted where it differs from PROPKA 3.1. The difference is documented, not removed. Reproducing a published number exactly requires PROPKA 3.1 | 0010 |
| D31 | The chain identifiers and residue numbers are restored after the Open Babel join, by `source/restore_residue_ids.sh`. Open Babel 3 rewrites both, which breaks the substitutions without reporting an error | 0009 |
| D30 | `source/dowser.tcl` is removed in Part I step 9, after the legacy pipeline has run. The pipeline copies this file but never loads it: VMD provides its own. `source/dowser_beta.tcl` stays, with its licence | 0008 |

## Plan

Phase A comes first: install the programs and run the legacy pipeline unchanged, so that
what seven years broke is known before anything is rewritten (D29). Part I is the
structural work that follows.

### Phase A - make it run, changing nothing

The legacy scripts are the only thing proven to have worked. Running them unchanged in a
2026 container attributes every failure to the environment rather than to a change made
here, and produces the list of what seven years broke (D29).

- [x] A1. Dockerfile with the five required programs: MOPAC (open source), Open Babel 3,
      VMD with Dowser, Chimera, PROPKA. GAMESS excluded (D19)
- [x] A2. Run the legacy short test unchanged inside the container. Record every failure.
      The repository is **copied** into the image rather than mounted, because `init.sh`
      modifies the clone
- [x] A3. Fix only what the environment broke. Update the decisions and documents from what
      A2 revealed, before any structural work begins

### Part I - structural work, no external software required

- [ ] 1. `mhcbi` installer in Python 3: does not modify the clone, repeatable, writes the
      existing `paths.out` and `pro_paths.out` unchanged. The test working directory moves
      outside the clone, to the configured work path
- [ ] 2. `mhcbi check`: reports each of the five required programs as found or missing, with
      version
- [ ] 3. Offline tests on the text-only scripts: heavy atoms and residues conserved,
      complex = receptor + ligand, file formats
- [ ] 4. `structure.py` plus one converted script. Must handle the 9, 12 and 13 field forms,
      the `PROT` segment identifier (D22) and preserve partial charges (D21)
- [ ] 5. Quoting and `set -u` across the remaining Bash; validation lives in Python
- [ ] 6. Licence change to AGPL-3.0, `THIRD-PARTY`, and the packaging minimum:
      `pyproject.toml`, one version number
- [ ] 7. Reconcile the scripts with actual practice: BFGS for hydrogen optimisation, `1SCF`
      for partial optimisations (D17)
- [x] 8. ~~Measure the tolerance against the archived MOPAC2016 results.~~ Closed without
      a tolerance: the quantity has no meaning across a change of program generation. The
      measurement was made and is recorded in ADR 0011 and `test/structural-comparison.md`
- [ ] 9. Delete the broken and unreachable files, now that the pipeline has been proven to
      run without them (ADR 0006). Separate commit. This includes `source/dowser.tcl` and the
      lines that copy it in `part1.sh`, `organizer.sh` and `organizer-sh` (D30)
- [ ] 9a. Checkpoint: focus audit, documentation, project state

Steps 1 and 3 to 9 are 2.2.0 work. 2.1.0 is released before them and carries one claim,
that the pipeline runs again (ADR 0012, D34).

Order matters. Phase A before everything, so that failures are attributable. Tests before
the quoting sweep, because 358 unquoted expansions cannot be changed safely without
something that proves the output is unchanged.

## Open questions

The numbers are stable identifiers. Open:

1. **24.** The exact default installation path for 2.1.0.
2. **28.** Which PDB form Facio consumed. Low importance: Facio is an engineering tool and
   replaceable (D24).

## Future

### First task after the release, small and not urgent

- Standard installation directory instead of the current folder-based layout
- Name the two pipeline options formally once a second implementation exists

### First for the next release

- Centralised logging and debugging. Today every script prints its own messages
- Convert the remaining text-transforming scripts to Python, one per commit

### Core and science

- Regenerating the reference structures of `test/si_short` and `test/si_straight` with the
  current software, as a deliberate decision with its own record. Now that the pipeline is
  known to run on current programs, moving the reference forward is a choice rather than a
  risk. Not done while the 2020 set is still the evidence that the method reproduces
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

### Documentation

- Add the reference for the two-step optimisation of stage 1. The published work cites the
  original methodology; the citation is not recorded here yet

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
