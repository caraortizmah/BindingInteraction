# The 2026 pipeline against the 2020 reference sets

Why the reference sets `si_short` and `si_straight` were replaced by structures from the
current pipeline, on 2026-12-27. Here "2020 set" means the PDB files of the tag `v2.1.0`.

The test asks one question: does the pipeline still build the molecules the way the manual
says? Waters placed, substitutions applied at the residues the list names, hydrogens added,
hydrogens optimised, all atoms optimised, and the complex separated into receptor and
ligand. The answer is yes, and the composition of what it builds matches the 2020 sets.

## What was compared

The nine structures of each test, from `calculations/final_pdbs/`, against the nine files of
the corresponding reference set. Composition only: how many atoms of each element.

| Test | Heavy atoms, C N O S | Hydrogens |
| --- | --- | --- |
| 3oxsstraight, all nine | identical to 2020 | 2 fewer on the complex and the receptor, equal on the ligand |
| 1bx2shortened, noW, three files | identical to 2020 | 1 more on the complex and the ligand, equal on the receptor |
| 1bx2shortened, P02_2A, three files | identical to 2020 | equal on all three: the substitution replaces HIS 12, the residue whose protonation differs |

`complex = receptor + ligand` holds exactly, for every element, in both tests and in both
the 2020 and the 2026 structures.

The hydrogens differ because PROPKA 3.5.1 assigns a protonation state that PROPKA 3.1 did
not, for groups whose predicted pKa lies near the working pH. See
`docs/adr/0010-propka-version-and-the-protonation-of-his-p-12.md`.

The P06 variant of the short test differs in its heavy atoms. The 2020 file held a
lysine at residue 16 of the peptide, from an older mutation list; the current list names
aspartic acid, and the 2026 structure holds it.

## What was not compared

**Energies.** A geometry optimised by MOPAC2016 belongs to that program's energy surface,
and a single point computed on it by MOPAC 23.2.6 mixes two parameterisations. The 2020
structures also carry waters placed by that era's Dowser and a protonation from PROPKA 3.1.
Reproducing the 2020 numbers would mean reinstating the whole 2020 stack, which is the
opposite of the goal of 2.1.0. See
`docs/adr/0011-validation-is-structural-not-numerical.md`.

Binding energies are reported for the current software, and are the scientific output of
the current work. They are not presented as reproducing anything from 2020.
