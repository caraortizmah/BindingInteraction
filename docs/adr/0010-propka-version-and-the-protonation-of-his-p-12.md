# ADR 0010: PROPKA 3.5.1 and the protonation of HIS P 12

Status: accepted
Date: 2026-12-25
Revised: 2026-12-26. The statements about comparing energies with 2020 are superseded by
ADR 0011. See Revision 1 at the end. The structural findings below stand.

## Context

With the repair of ADR 0009 in place, the legacy short test was run end to end in the
Docker image of ADR 0007 and its output compared with `test/si_short`, the structures the
pipeline produced in 2020 with MOPAC2016, Open Babel 2 and PROPKA 3.1.

The comparison is close to exact.

| Structure | Element counts, 2026-12-25 | Element counts, 2020 |
| --- | --- | --- |
| Complex, no substitution | C 229, H 357, N 65, O 72, S 1 | C 229, H 356, N 65, O 72, S 1 |
| Receptor | C 153, H 243, N 46, O 52, S 1 | identical |
| Ligand, the peptide | C 76, H 114, N 19, O 20 | C 76, H 113, N 19, O 20 |

Every heavy atom count is identical. The receptor is identical including its hydrogens.
The peptide carries one hydrogen more than in 2020, and the complex carries that same
hydrogen through the peptide. The identity complex = receptor + ligand holds exactly, for
every element, in both the 2026 and the 2020 structures.

Counting hydrogens per residue locates the difference precisely. It is **HIS 12 of the
peptide, chain P**: eight hydrogens in 2026 against seven in 2020. The histidine is
protonated, and therefore positively charged, where the 2020 run left it neutral. The run
log records the proton being added, as `H(ATOM 583 HE2 HIS P 12)`. The same residue
accounts for the single hydrogen of difference in the complex. No other residue differs.

This is not a defect of the pipeline. PROPKA predicts the protonation state of ionisable
groups, and the project has moved from PROPKA 3.1 to PROPKA 3.5.1. Seven years of
corrections separate them, and a histidine whose predicted pKa lies near the working pH is
exactly the case where two versions can disagree. The pipeline applied the prediction it
was given.

It also confirms the structural criteria that ADR 0001 requires of a reproducing run:
heavy atoms and residue counts conserved, only hydrogens differing and only where PROPKA
acted, and complex = receptor + ligand exact. The core of the method is reproducible on a
current system.

The practical weight of the difference is limited and should be stated precisely rather
than dismissed:

- The substitutions are unaffected. Chimera applies them to the residue named in the
  mutation list, which the protonation state does not touch. In the P02 variant residue 12
  becomes a lysine, so the histidine in question is not even present.
- For a binding energy the extra proton is balanced. It is present in the complex and in
  the ligand and absent from the receptor, so it cancels in complex minus receptor minus
  ligand. The quantity remains well defined and the structures remain comparable with each
  other.
- The absolute energies are not comparable with the published ones for any structure that
  contains this histidine, because a charged residue interacts differently from a neutral
  one. How much the binding energies themselves move has not been measured.

## Decision

The project continues with **PROPKA 3.5.1**, and accepts its assignment.

A newer version of a scientific program is the better estimate unless there is evidence
against it, and no such evidence exists here. Pinning the pipeline to the prediction of
2020 would freeze a known-superseded result in order to make a number match.

The difference is documented rather than removed. Anyone who needs to reproduce the
published numbers exactly, rather than the method, should install PROPKA 3.1 and expect
HIS P 12 to come out neutral. That is a deliberate archaeological exercise, not the
supported path.

The tolerance of open question 22 is therefore measured against the protonation that
PROPKA 3.5.1 assigns, and the comparison with the 2020 energies is reported with this
difference stated.

## Alternatives considered

**Pin PROPKA to 3.1.** Rejected. It reverses the reason for the upgrade, it ties the
pipeline to a version that current environments no longer package, and it would make every
future result depend on a prediction that its own authors have since revised.

**Override the assignment and force the 2020 protonation.** Rejected. It would record a
protonation state that the current method does not support, for the sole purpose of
matching an older number, and it would have to be repeated for every structure where the
two versions disagree.

**Treat the difference as a failure to reproduce.** Rejected. ADR 0001 defines the
structural criteria, and the run meets all of them. The difference is confined to the
hydrogens of a single residue that PROPKA acted on, which is the case that ADR 0001
explicitly allows.

## Consequences

The short test is reproducible on a current system, and the difference from 2020 is known,
localised and explained. That is a stronger position than a run that had simply worked from
the start, because the comparison against frozen evidence has now been exercised and the
one deviation has been traced to its cause.

Energies are compared against 2020 with this protonation difference stated. No document may
present a 2026 absolute energy as reproducing a published one for a structure containing
HIS P 12.

The protonation prediction is part of the method, so the PROPKA version belongs with the
other recorded versions of the environment. It is pinned in `docker/Dockerfile` and changes
only deliberately.

Because the pipeline is now known to work on current software, the reference structures of
`test/si_short` and `test/si_straight` may be regenerated at a chosen moment, as a
deliberate decision with its own record, rather than being treated as untouchable. Doing so
would remove this difference by moving the reference forward. It is not done now: the 2020
set is the evidence that the method still reproduces, and that evidence is worth keeping
until the energies have been compared.

Whether the protonation of HIS P 12 enters the restricted optimisation of a nearby
substitution, which selects atoms within 2 angstroms of the substituted residue, has not
been measured. It is recorded with open question 22 rather than assumed either way.

## Revision 1, 2026-12-26

ADR 0011 closed open question 22 without a tolerance and decided that validation is
structural. Three statements above were written while that question was still open and no
longer hold.

**"The tolerance of open question 22 is therefore measured against the protonation that
PROPKA 3.5.1 assigns."** There is no tolerance. The question is closed. The assignment
PROPKA 3.5.1 makes is the one the current pipeline uses, and the result is compared with
2020 on composition.

**"Energies are compared against 2020 with this protonation difference stated."** Energies
are not compared with 2020. A geometry optimised by MOPAC2016 belongs to that program's
energy surface, so a single point computed on it by a current MOPAC mixes two
parameterisations. Binding energies are computed and reported for the current software.

**"That evidence is worth keeping until the energies have been compared."** The condition
cannot be met and is withdrawn. The reference sets are replaced on the structural evidence
recorded in `test/structural-comparison.md`.

The rest of this record stands, and the reasoning about how the difference enters a binding
energy is unchanged: the extra proton is present in the complex and in the ligand and
absent from the receptor, so it cancels in complex minus receptor minus ligand. The same
form of cancellation holds for the straight test, where the current run carries two
hydrogens fewer than 2020 in the complex and in the receptor and the same number in the
ligand.

Whether the protonation of HIS P 12 enters the restricted optimisation of a nearby
substitution has not been measured. It is recorded as an open item rather than assumed
either way.
