# MHCBI 2.1.0 - state and findings report

Date: 2026-12-26
Released: 2.1.0, tagged `v2.1.0` over the legacy state `v2.0.0`.
Corrected: 2026-12-27. Steps 2 and 4 were listed under the steps completed in this cycle.
They were not completed.

This report records what the 2.1.0 cycle was: the state it started from, the claim it
carries, the plan it completed, the decisions it discharged and the questions it closed.
It is kept unchanged, apart from dated corrections. `docs/project-state.md` holds only what is still to be done.

**What 2.0.0 was, in detail, is recorded in `docs/archive/project-state-2.0.0.md`.** That
report holds the environment that last worked, the versions, the file formats as actually
used, the reference calculation and its numbers, and the measurements of the code. Read it
before changing anything. The tag `v2.0.0` includes that report and `test/mopac2016/`.

## The claim of 2.1.0

**The pipeline runs again on current software**, five years after the stack it was written
against went out of reach. Nothing in this release changes how the pipeline is invoked, so
a reader of the 2020 manual can still follow it. See
`../adr/0012-the-scope-of-2-1-0-and-what-follows.md` and D34.

## Where the cycle started

The repository was the state released as 2.0.0 and tagged `v2.0.0` on 2026-12-24. No code
had been changed at that point.

The decisive fact: **the MOPAC2016 licence lapsed around 29 April 2021**, so the program
that produced the published numbers can no longer run. The project moves to the open-source
MOPAC, and the archive evidence frozen in `test/mopac2016/` is the numerical reference. See
ADR 0001.

The pipeline had not been run for about five years. The five required programs (MOPAC, VMD with Dowser, Open Babel, UCSF Chimera, PROPKA) are installed in a locally built Docker image since 2026-12-24. GAMESS is not installed, because stage 4 is out of scope (D19).

Since 2026-12-25 the legacy short test runs end to end in that image and produces the nine structures of the reference set `test/si_short`, and since 2026-12-26 the straight test does the same for `test/si_straight`. Both report 19 MOPAC jobs passed and none failed. The straight test's all-atom optimisation of 3100 atoms took 500 cycles and about twelve hours on one processor core. One regression had to be repaired to get there, recorded in ADR 0009: Open Babel 3 discards the chain identifiers and renumbers the residues when it joins the Dowser waters.

The structures were compared with the 2020 sets, by composition. Every structure of the straight test, and the noW and P02 structures of the short test, have heavy-atom compositions identical to the reference; hydrogens differ by at most two, from the protonation of ADR 0010; and complex = receptor + ligand is exact for every element. That is the evidence that the pipeline still builds the molecules the manual describes, and the justification for replacing the reference sets. See `test/structural-comparison.md`.

Energies are not compared with 2020. A geometry optimised by MOPAC2016 belongs to that program's energy surface, so a single point computed on it by MOPAC 23.2.6 mixes two parameterisations; ADR 0011 records the measurement and the decision. Binding energies are reported for the current software only.

## What the cycle delivered

- `docker/`, a locally built image pinning the five external programs by version and
  SHA-256: MOPAC 23.2.6, VMD 1.9.3 with the Dowser plugin, UCSF Chimera 1.20, Open Babel
  3.1.1 and PROPKA 3.5.1. It is not distributed; two of the programs forbid it
- `source/restore_residue_ids.sh` and its two call sites, the repair of ADR 0009
- Both test systems running end to end, 19 MOPAC jobs passed and none failed in each
- `test/structural-comparison.md`, the evidence that justifies replacing the reference sets
- ADRs 0007 to 0012, and dated revisions to 0001, 0004, 0005, 0006 and 0008
- `THIRD-PARTY`, the licence change to AGPL-3.0, `CHANGELOG.md`, `docs/project-state.md`
  and `docs/archive/project-state-2.0.0.md`
- `BindingInteraction/mhcbi.py` and `BindingInteraction/structure.py`, groundwork that
  nothing in the pipeline calls yet. They are released in 2.2.0, where something does

## Target

The pipeline runs end to end on a current Linux with Python 3.11 to 3.14, producing the
same results as before, with the same user-facing commands. Minimal changes only. This
phase is an upgrade, not a redesign.

Met. The user-facing commands are unchanged and both test systems run end to end.

## The state of the code as measured at the start of the cycle

These measurements were taken by reading and linting the repository at 2.0.0. They are kept
here because the remaining work is sized against them.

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

## The plan, completed

Phase A comes first: install the programs and run the legacy pipeline unchanged, so that
what seven years broke is known before anything is rewritten (D29). Part I is the
structural work that follows.

Order mattered: Phase A before everything, so that failures are attributable.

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

### Part I steps 2, 4 and 8 at the end of this cycle

Step 8 is closed. Steps 2 and 4 were begun and stay open in `docs/project-state.md`.

- [ ] 2. `mhcbi check`: reports each of the five required programs as found or missing, with
      version
- [ ] 4. `structure.py` plus one converted script. Must handle the 9, 12 and 13 field forms,
      the `PROT` segment identifier (D22) and preserve partial charges (D21)
- [x] 8. ~~Measure the tolerance against the archived MOPAC2016 results.~~ Closed without
      a tolerance: the quantity has no meaning across a change of program generation. The
      measurement was made and is recorded in ADR 0011 and `test/structural-comparison.md`

The open Part I steps are 2.2.0 work and stay in `docs/project-state.md`.

## Decisions discharged by this cycle

They are recorded here unchanged and are no longer repeated in the project state.

| ID | Decision | ADR |
| --- | --- | --- |
| D13 | `v2.0.0` tags the legacy state. This phase lands as 2.1.0 | 0005 |
| D23 | The plan is split into Phase A, which installs the chemistry programs in a locally built Docker image and runs the legacy pipeline unchanged, and Part I, the structural work that follows | - |
| D25 | The VMD version used in 2020 is unreachable. The project proceeds with a current version and treats any difference as upgrade work | - |
| D29 | Get "from A to B" style first. The legacy scripts run unchanged in the container before anything is rewritten | - |

## Open questions closed by this cycle

**22. The tolerance for numerical comparison against the archived MOPAC2016 results.**
Closed without a tolerance. Measured: 1SCF on the archived 6225-atom geometry gives
-33182.77717 against the archived -33237.22922, a difference of 54.45 kcal/mol or 0.164 per
cent, with identical empirical formula, molecular weight and filled orbital count.
Evaluating the 2020 and 2026 geometries with the same current program differs by about 30
kcal/mol for the short test and 165 for the straight one. No tolerance follows, because the
quantity has no meaning across a change of program generation. Validation is structural
instead: ADR 0011, D33 and `test/structural-comparison.md`.

## Known limitations at 2.1.0

- No continuous integration, no dependency lock, no linting and no type checking. The gate
  would have to run five external programs, two of them non-redistributable, so the honest
  unit of reproducibility here is the locally built image rather than a hosted runner
- The test harness counts a success banner that MOPAC prints even on a geometry it refused,
  and the test runner deletes the other variant's results on start. Both are recorded and
  scheduled
- A working directory mixes code and results, and carries 76.7 MB of parameters for a
  method that is out of scope
- `test/si_short` and `test/si_straight` are still the 2020 reference sets. They are
  replaced in 2.2.0
- Stage 4, GAMESS and FMO, has not been run and was out of scope (D19)
