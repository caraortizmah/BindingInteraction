# ADR 0011: Validation is structural, not numerical

Status: accepted
Date: 2026-12-26
Revised: 2026-12-27. The reference sets are replaced, as the consequences below foresee. The
2020 structures are in the tag `v2.1.0`.

Supersedes the numerical part of ADR 0001.

## Context

ADR 0001 set two criteria for deciding whether the upgraded pipeline still reproduces the
published work: structural facts had to match exactly, and coordinates and energies had to
agree within a tolerance that would be measured rather than assumed. The structural half
has been met. The numerical half was attempted after the two tests ran, and the attempt
showed that the question as posed cannot be answered.

What was measured:

- On the identical geometry of `test/mopac2016`, 6225 atoms, MOPAC2016 20.119L and MOPAC
  23.2.6 differ by 54.45 kcal/mol in the heat of formation, 0.164 per cent.
- Evaluating the 2020 and the 2026 geometries with the same current program gives binding
  energies that differ by about 30 kcal/mol for the short test and about 165 for the
  straight one.

The second figure is the one that matters, and it is not a defect. A geometry optimised by
MOPAC2016 sits at a minimum of that program's energy surface. A single point computed on it
by MOPAC 23.2.6 evaluates a different surface at a point chosen for the old one, so the two
parameterisations are mixed and the number belongs to neither. The 2020 structures also
carry waters placed by the Dowser of that time and a protonation assigned by PROPKA 3.1.

Reproducing the 2020 energies would therefore require reinstating the whole 2020 stack:
MOPAC2016, PROPKA 3.1, that version of Chimera, that version of Open Babel. That is the
opposite of what 2.1.0 is for, and it would produce a number that says nothing about
whether the method works today.

## Decision

The test validates **construction**, not the reproduction of energies.

The pipeline is reproducing the published method when it builds the molecules the manual
describes: waters placed, substitutions applied at the residues the list names, hydrogens
added, hydrogens optimised, every atom optimised, and the complex separated into receptor
and ligand; and when the composition of the result matches the reference set.

Measured on 2026-12-26 and recorded in `test/structural-comparison.md`: every structure of
the straight test, and the noW and P02 structures of the short test, have heavy-atom
compositions identical to the 2020 reference. Hydrogens differ by at most two, from the
protonation of ADR 0010. `complex = receptor + ligand` is exact for every element in both
tests.

Binding energies are computed and reported for the current software. They are the
scientific output of the current work. They are not compared with 2020 and no document
presents them as reproducing a published number.

Open question 22, the numerical tolerance against `test/mopac2016`, is closed. It asked for
a quantity that cannot be given a meaning across a change of program generation.

## Alternatives considered

**Reinstate the 2020 software and compare like with like.** Rejected. It would validate an
environment the project has deliberately left, it is a large effort for a number with no
forward use, and three of the five programs are no longer distributed in those versions.

**Report the energy differences as a tolerance anyway.** Rejected. A tolerance is a
statement about agreement, and 165 kcal/mol between two geometries of the same complex is
not agreement with a wide margin; it is a comparison of two different things.

## Consequences

The reference sets `test/si_short` and `test/si_straight` are replaced by structures from
the current pipeline, justified by the structural comparison rather than by energies. The
2020 energies are not carried forward.

Future upgrades are judged the same way. A change of program version is expected to move
absolute energies, and the question asked of it is whether the construction still holds and
whether the relative quantities of a single consistent run remain sound.

ADR 0001 keeps its structural criteria and its account of the MOPAC2016 licence. Its
requirement of a measured numerical tolerance no longer applies.
