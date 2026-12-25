# ADR 0009: Restore chain and residue identifiers after the Open Babel join

Status: accepted
Date: 2026-12-25

## Context

Step A2 ran the legacy short test unchanged in the Docker image of ADR 0007, with MOPAC
23.2.6, Open Babel 3.1.1, PROPKA 3.5.1, VMD 1.9.3 and UCSF Chimera 1.20. Stage 1 completed
and every MOPAC job ended normally, but stages 2 and 3 produced no structure at all.

The cause is a change in Open Babel between version 2, used until 2020, and version 3.
`source/dowser_loops_script.sh` merges the structure with the waters that Dowser placed:

    ${BABEL} processed-for-dowser.pdb ${k} -O step_"$iter".pdb -j

Open Babel 3 rewrites the identification of every atom in a joined molecule. It relabels
the chains sequentially as A, B, C, discarding the original letters, and it renumbers the
residues of each chain from 1. Open Babel 2 preserved both, as `test/mopac2016/` shows, and
Open Babel 3 offers no write option that asks for the earlier behaviour.

The method identifies the peptide by chain P, and the list of substitutions names residues
by their number in the original structure. Both are destroyed by the join. On
`test/1bx2shortened.pdb`, chain P became C and the peptide, numbered 7 to 20, became 1 to
14. The consequences cascade:

1. `mutmaker.sh` writes `swapaa lys #0:12.P`. With no chain P in the model, Chimera
   substitutes nothing, reports no error, and writes the structure unchanged.
2. `script_joincoorspdb_to_mop.sh` searches the substituted file for the chain and residue
   number, finds neither, and its line numbers come out empty. The awk ranges then
   degenerate and the structure is written twice, 1452 atoms instead of 726.
3. MOPAC refuses the duplicated geometry, `ATOMS 727 AND 1 ARE SEPARATED BY 0.0000
   ANGSTROMS`, yet still prints `JOB ENDED NORMALLY`, so `tester.sh` counts the job as
   passed.
4. `script_build_spmop.sh` keeps only chains A, B and P, so `calculations/final_pdbs/`
   stays empty and no binding energy can be computed.

The second effect is worse than the first. A substitution named at residue 16 silently does
nothing, and one named at residue 12 reaches a different residue than the one intended. A
run could therefore have produced plausible numbers for the wrong structures.

## Decision

The identifiers are restored immediately after the join, by `source/restore_residue_ids.sh`.

Open Babel preserves the atom order, so the file it writes corresponds atom by atom to the
files given to it. The script copies columns 22 to 27 of each coordinate line, the chain
identifier, the residue number and the insertion code, from those files into the joined
file. Coordinates, atom names and residue names are left as Open Babel wrote them. If the
atom counts do not match, the file is left unchanged and the script fails, rather than
writing a structure whose atoms carry the identification of other atoms.

The script runs after both Open Babel branches of `dowser_loops_script.sh`. On the branch
for Open Babel 2 it changes nothing, because that version preserved the identifiers.

This is a repair of what the environment broke, in the sense of ADR 0003 and of the
decision to run the legacy scripts unchanged first. It is not a redesign of the water step.

Verified on the short test. The peptide keeps chain P and residues 7 to 20, 19 MOPAC jobs
end normally against 7 before the fix, and `calculations/final_pdbs/` holds the nine
structures that `test/si_short` contains. Whether the numbers reproduce the published
results is a separate question, measured in Part I.

## Alternatives considered

**Join the waters without Open Babel.** The water records could be appended to the
structure by a few lines of awk, which would remove the dependency on the join entirely and
with it the whole class of defect. Not chosen for this phase: it replaces a working step
instead of repairing what the environment broke, and the Open Babel call also perceives
bonds and normalises the file in ways that have not been measured. Recorded as a candidate
for Part I.

**Renumber the mutation list instead.** The list could name residues by their position
after the join. Rejected: it would make the list depend on the behaviour of an external
program, it would silently invalidate every list written before 2026, and the published
work names residues in the numbering of the original structure.

**Pin Open Babel to version 2.** Rejected: version 2 is no longer packaged by current
distributions, and the goal of 2.1.0 is a pipeline that runs on a current system.

## Consequences

The peptide keeps the chain and numbering of the input structure through the whole
pipeline, so mutation lists written for the published work remain valid.

`source/restore_residue_ids.sh` must be copied wherever the dowser step runs.
`source/organizer.sh` and `source/part1.sh` are changed accordingly. A future installer
that replaces those scripts carries the same obligation.

The fix depends on Open Babel preserving the atom order of its inputs. The script checks
the atom count, which detects a change in the number of atoms but not a reordering. If a
later version of Open Babel reorders atoms, the check must be strengthened.

Two defects found alongside are not addressed here, because they are robustness problems of
the legacy scripts rather than consequences of the environment. Both are recorded for Part
I: Chimera substituting nothing without reporting an error when the selection is empty, and
`script_joincoorspdb_to_mop.sh` continuing with empty line numbers instead of stopping. A
third, `tester.sh` counting a MOPAC job that reported `GEOMETRY IN ERROR` as passed, is
recorded with them.
