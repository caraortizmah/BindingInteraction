# MOPAC2016 archive evidence

**This folder is archive evidence. Nothing here is run, and nothing here is regenerated.**

These files were produced on 28 April 2020 by MOPAC2016, Version 20.119L, under a
non-commercial licence that lapsed around 29 April 2021. That program can no longer be run,
so these files are the only surviving record of what it produced. They are frozen.

They exist for two purposes:

1. To compare against, when the same input is run under the open-source MOPAC. The
   reference and validation strategy is recorded in its own architecture decision record.
2. To document the three file formats the pipeline actually handles, so that format work
   can be tested without any chemistry software installed.

## The files

| File | What it is |
| --- | --- |
| `1BX2_P11_2A.mop` | the MOPAC input. 9 whitespace fields per coordinate line, coordinates at fields 7, 8, 9 |
| `1BX2_P11_2A.arc` | the MOPAC archive output. 12 fields, because each coordinate carries a `+0` flag; coordinates at fields 7, 9, 11 |
| `1BX2_P11_2A.pdb` | written by MOPAC with the `PDBOUT` keyword. 13 fields: `PROT` in columns 73-76, the standard segment-identifier field, and the atomic partial charge in the temperature-factor column |

The full `.out` file, 2.5 MB of mostly SCF iteration tables, is deliberately not committed.
Its result block is summarised below.

## The calculation

    PL  MOZYME EPS=78.4 GNORM=20 OPT("P 11"=2.0,"P  14"=3.0,"P19"=2.0) 1scf html cutoff=6

| | |
| --- | --- |
| Program | MOPAC2016, Version 20.119L, 64 bits |
| Date | Tue Apr 28 13:57:18 2020 |
| Method | PM7, MOZYME, EPS=78.4, 1SCF |
| System | 6225 atoms, C2030 H3053 N541 O590 S11 |
| Chains | A 2920 atoms, B 3078, P 227. Highest residue number 193 |
| Heat of formation | **-33237.22922 kcal/mol** = -139064.56705 kJ/mol |
| Total energy | -567812.33057 eV |
| Coordinate range | -59.73 to 38.60 |
| Wall clock | 5 min 47 s. Computation time 9 min 5 s |

The three spellings `"P 11"`, `"P  14"` and `"P19"` are three forms MOPAC accepts for naming
a residue and a radius. They are not an inconsistency.

Note that this input is a single point, `1SCF`, despite the `_2A` name and the `OPT(...)`
keyword. BFGS was used for hydrogen optimisation and `1SCF` for the partial optimisations.
Those refinements are not reflected in the committed scripts. Reconciling the scripts with
what was actually done is recorded as a decision in the project state document.

## Comparing against this

Run `1BX2_P11_2A.mop` under the open-source MOPAC and compare the heat of formation and the
geometry against `1BX2_P11_2A.arc`. The difference measured there decides the tolerance for
the whole project. That tolerance is not yet established.

Do not expect the numbers to match exactly. A different version of a semi-empirical
optimiser reaches a different local minimum. Do not compare these files byte for byte.
