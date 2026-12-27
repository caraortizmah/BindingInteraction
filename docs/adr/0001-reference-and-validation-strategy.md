# ADR 0001: Reference and validation strategy

Status: accepted
Date: 2026-12-24
Revised: 2026-12-26. The requirement of a measured numerical tolerance is superseded by
ADR 0011. The structural criteria below stand.
Revised: 2026-12-27. `test/si_short` and `test/si_straight` hold structures of the current
pipeline. Until `v2.1.0` they held those of 2020.

## Context

The pipeline was last run in April 2020. Its results support two publications:

1. J. Chem. Inf. Model., 2019, 59(12), 5148-5160. DOI 10.1021/acs.jcim.9b00672
2. Brief. Bioinform., 2021, 1-8. DOI 10.1093/bib/bbab171

Before any change, something is required that can report whether a change altered a result.

Two sources are available.

**The committed test data.** `test/si_short` and `test/si_straight` hold genuine pipeline
output, not copies of the input. Coordinates have shifted from optimisation: atom `N` of
`ALA A 52` moves from `-19.990 5.422 -0.378` in the input to `-20.053 5.377 -0.365` in the
output. The files satisfy an exact invariant, complex = receptor + ligand: 723 = 495 + 228
for `noW`, 728 = 495 + 233 for `P02`, 731 = 495 + 236 for `P06`. Between input and final
output every heavy atom is conserved, 229 C, 65 N, 72 O and 1 S, and every residue count is
unchanged at 15, 18 and 14 per chain. Only hydrogens change, 358 to 356, both lost from
chain A, which is PROPKA deprotonating a receptor residue.

**The archive evidence**, frozen in `test/mopac2016/`. It records a PM7 MOZYME single point
on 6225 atoms run under MOPAC2016 Version 20.119L, with a heat of formation of
-33237.22922 kcal/mol.

Three facts constrain how these can be used.

First, the MOPAC2016 licence lapsed around 29 April 2021. The program that produced the
published numbers can no longer be run, so the published numbers cannot be regenerated on
demand. The project moves to the open-source MOPAC.

Second, byte-for-byte comparison is neither achievable nor wanted. A different version of a
semi-empirical optimiser reaches a different local minimum, so coordinates and heats of
formation differ in their last digits even when nothing is wrong.

Third, the committed test data covers only the end of stage 3.

## Decision

The reference has two parts, frozen, and compared on content rather than bytes.

`test/si_short` and `test/si_straight` are the structural reference. `test/mopac2016/` is
the numerical reference for the move to the open-source MOPAC.

Validation is split into two kinds, which must not be confused.

**Structural validation.** Atom counts, element composition, residue counts, chain
composition, the complex = receptor + ligand invariant, and file formats. These do not
depend on the version of any external program and must match exactly.

**Numerical validation.** Coordinates and energies. The procedure is to run
`test/mopac2016/1BX2_P11_2A.mop` under the open-source MOPAC and compare the heat of
formation and the geometry against the archived `1BX2_P11_2A.arc`. The tolerance is decided
from that measured difference, not assumed in advance.

Validation in this project therefore means: the pipeline runs end to end, the structural
checks hold exactly, and the numerical results agree with the archive evidence within the
measured tolerance. It does not mean bit-for-bit reproduction, and no document may claim
otherwise.

The Chimera rotamer swap using the Dunbrack library is the path that produced the published
results. It is the evidence that the work reproduces, and it must keep working through
every change in this phase.

Formatting is treated flexibly. PDB conventions and the output of other programs have
changed over seven years and will change again. Differences in whitespace, column padding,
record ordering and provenance headers are not failures. Only the structural facts and the
numbers within tolerance are.

## Alternatives considered

**Byte-for-byte comparison.** Rejected: it cannot survive a change of MOPAC version, so it
would fail for reasons unrelated to any defect in this code.

**Regenerating the reference with current software before comparing.** Rejected: it would
discard the only link to the published results.

**Trusting the existing `test/test_mhcbi.sh`.** Rejected: it only checks that files and
folders exist and never compares a number, so it cannot detect a changed result.

## Consequences

- The pipeline cannot be fully validated until the five external programs are installed.
  Installing them is a numbered step in the plan, not an assumption.
- The structural checks can be written and run without any chemistry software installed.
- The tolerance must be measured before any claim of validation. Until then, no document in
  this repository may state that the upgraded pipeline reproduces the published results.
- The 2020 reference run produced PROPKA warnings for HIS 93 B and PHE 11 P. A run that
  reproduces this state should reproduce those warnings. A clean run is a difference to
  investigate, not an improvement.

## Required tests

- Heavy atoms and residue counts conserved from input to final output
- Only hydrogens differ, and only in residues PROPKA acted on
- complex = receptor + ligand, exactly, for every variant
- File formats of each generated file unchanged
