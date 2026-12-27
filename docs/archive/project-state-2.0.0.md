# MHCBI 2.0.0 - state and findings report

Date: 2026-12-24
Status: archived record of the state released as 2.0.0, tagged `v2.0.0`.
Corrected: 2026-12-26. The archive carries both optimisation marks. The section on the
`.arc` format stated that every coordinate carries `+0`, and that the `+1` form does not
appear in the archive. Reading the file atom by atom shows otherwise, and the marks record
which atoms the published calculation was free to move, so the error hid information about
the method rather than a detail of the format.
Corrected: 2026-12-27. The known limitations said that no `.arc` or `.mop` file is committed.
The tag `v2.0.0` holds one of each, in `test/mopac2016/`.

This document records what MHCBI 2.0.0 was, what environment it ran in, and what was
measured about it before the 2026 upgrade began. It is written after the fact, from the
repository and from archive files of the last working runs. It is the starting point the
2.1.0 work is measured against.

Nothing in this document is a plan. Planning is recorded separately, in the project state
document.

## What the software is

A pipeline that calculates peptide-MHC binding energy using semi-empirical quantum
mechanical methods. It orchestrates external programs through four stages:

1. Add water molecules with Dowser inside VMD, then optimise the geometry with MOPAC.
2. Create variants by swapping residues with the Dunbrack rotamer library inside UCSF
   Chimera, then optimise partially.
3. Assign protonation states with PROPKA and run single points with MOPAC, splitting each
   structure into complex, receptor and ligand.
4. Optional: binding energy under the Fragment Molecular Orbital method in GAMESS, with
   fragmentation performed by hand in the Facio graphical program.

Published applications:

1. J. Chem. Inf. Model., 2019, 59(12), 5148-5160. DOI 10.1021/acs.jcim.9b00672
2. Brief. Bioinform., 2021, 1-8. DOI 10.1093/bib/bbab171

## The environment that last worked

From `pro_paths.log` and the MOPAC output headers of the April 2020 runs.

| Program | Version and location in 2020 | Note |
| --- | --- | --- |
| MOPAC | MOPAC2016, Version 20.119L, 64 bit, `/opt/mopac/MOPAC2016.exe` | Site 28129, non-commercial. Licence had 366 days remaining on 2020-04-28, so it lapsed about 2021-04-29 |
| UCSF Chimera | 1.13.1, `/opt/UCSF/Chimera64-1.13.1/bin/chimera` | not 1.9, which is what a dead script hardcodes |
| Open Babel | 2.x, `/usr/bin/babel` | 3.1.1 was also installed at `/usr/local/bin/obabel` but was **not** the configured one |
| VMD | `/usr/local/bin/vmd` | version not recorded |
| PROPKA | 3.1, `/home/caom/bin/propka31` | |
| GAMESS | `no-gamess` | not configured; stage 4 was not exercised |
| Facio | not configured | fragmentation done by hand; test data ships pre-made `.inp` files |

A consequence that matters for the upgrade: **the last working runs used Open Babel 2**.
The `ver_babel >= 3` branches in `script_dow_to_mopac.sh` and `dowser_loops_script.sh`
were therefore never exercised in a successful run.

## The reference calculation

From `1BX2_P11_2A.out`, `.arc`, `.mop` and `.pdb`, run 2020-04-28.

| | |
| --- | --- |
| Method | PM7, MOZYME, EPS=78.4, 1SCF |
| System | 6225 atoms. C2030 H3053 N541 O590 S11 |
| Chains | A 2920 atoms, B 3078, P 227. Highest residue number 193 |
| Heat of formation | **-33237.22922 kcal/mol** = -139064.56705 kJ/mol |
| Total energy | -567812.33057 eV |
| Wall clock | 5 minutes 47 seconds. Computation time 9 minutes 5 seconds |
| Coordinate range | -59.73 to 38.60 |

The MOPAC keyword line in that run was:

    PL  MOZYME EPS=78.4 GNORM=20 OPT("P 11"=2.0,"P  14"=3.0,"P19"=2.0) 1scf html cutoff=6

Three things to note, all confirmed as domain ground truth:

- The three spellings `"P 11"`, `"P  14"` and `"P19"` are three forms MOPAC accepts for
  naming a residue and a radius. They are not three different conventions in conflict.
- BFGS was used for hydrogen optimisation; `1SCF` was used for the partial optimisations.
- **These were later refinements that are not reflected in the committed scripts.** The
  committed `script_joincoorspdb_to_mop.sh` writes a different keyword line. The published
  work therefore used inputs beyond what the repository generates. Reconciling the scripts
  with what was actually done is work for 2.1.0.

## File formats, as actually used

### MOPAC archive, `.arc`

    N(ATOM      1  N   LYS A   2) -13.49811056 +0 -15.09545773 +0 -20.63147572 +0

Twelve whitespace fields, because each coordinate carries an optimisation flag.
Coordinates are read at fields 7, 9 and 11. All 6225 lines parse.

The flag is not always `+0`. Of the 6225 atoms, 6146 carry `+0` and 79 carry `+1`: the
atoms selected by `OPT("P 11"=2.0,"P  14"=3.0,"P19"=2.0)` in the keyword line. The marks
record which atoms the calculation was free to move, so the archive carries the restraint
of the published partial optimisation and not only its geometry. The field count is twelve
either way.

### MOPAC input, `.mop`

    N(ATOM      1  N   LYS A   2) -13.49811056    -15.09545773    -20.63147572

Nine fields, no flags. Coordinates at fields 7, 8 and 9. All 6225 lines parse.

A second form exists: `script_joincoorspdb_to_mop.sh` writes restrained atoms with `+1`
after each coordinate, which gives twelve fields. The archive carries both marks, as
recorded above.

### PDB written by MOPAC, with `PDBOUT`

    ATOM      1  N   LYS A   2     -13.498 -15.095 -20.631  1.00 -0.67      PROT N

Thirteen whitespace fields. Two differences from the pipeline's own PDB files:

- `PROT` occupies **columns 73 to 76**, which is the standard PDB segment identifier
  field. It is not a MOPAC invention; it is a standard field that most tools ignore.
- The eleventh column, normally the temperature factor, holds the **atomic partial
  charge**: -0.67, -0.03, 0.56 and so on.

Only `script_H_mut.sh` handles this, with `gsub(/PROT/,"    ")`, which preserves column
positions correctly.

### PDB written by the pipeline

    ATOM      1  N   ALA A  52     -20.053   5.377  -0.365  1.00  0.00           N

Twelve fields, no segment identifier, and the charge column written as a constant `0.00`.
These come from `script_arc_to_pdb_s.sh`, an awk conversion of the `.arc`, not from MOPAC.
The partial charges present in a MOPAC `PDBOUT` file are therefore not carried into
`final_pdbs`.

## Measurements of the code at 2.0.0

| Measurement | Value |
| --- | --- |
| Scripts in `source/` | 57 |
| Of those, needing no external program | 24 |
| Lines of shell | about 3500 |
| shellcheck 0.12 findings | 872 total: 29 errors, 215 warnings, 483 info, 145 style |
| Unquoted expansions | 358 |
| Unchecked `cd` | 106 |
| Loops over `ls` output | 24 |
| Scripts that fail to parse | 1, `source/script_H_charges_aux.sh` |
| Code files unreachable from any entry point | 18 |
| Distinct printf formats writing a structure line | 31 |

Known structural facts about the installation procedure: `init.sh` moves files out of
`BindingInteraction/` into the repository root, and `install.sh` moves five more, so the
installation modifies the git clone and cannot be run twice. `clean.sh` exists to undo it.

## The committed test data

`test/si_short` and `test/si_straight` hold genuine pipeline output, verified:

- Coordinates have moved from optimisation, so they are not copies of the input.
- complex = receptor + ligand holds exactly: 723 = 495 + 228, 728 = 495 + 233,
  731 = 495 + 236.
- Every heavy atom is conserved from input to output, 229 C, 65 N, 72 O, 1 S, and every
  residue count is unchanged. Only hydrogens differ, 358 to 356, both lost from chain A,
  which is PROPKA deprotonating a receptor residue.

## The last recorded test run

From `Straight_test.output`: **19 passed, 0 failed, 1 incomplete.** The incomplete item was
"Stage 3: Overall substituted and charged PDB structures found".

PROPKA reported, six times each:

    Missing atoms or failed protonation for HIS  93 B (BBN)
    Missing atoms or failed protonation for PHE  11 P (BBN)
    Unexpected number (8) of atoms in residue VAL  20 P
    Unexpected number (9) of atoms in residue ASN  86 A

Dowser found no waters on the first iteration, which the user manual documents as normal.

**The reference run was not clean.** An upgraded pipeline that reproduces this state should
reproduce these warnings too. A run that is suddenly clean is a difference to investigate,
not an improvement.

## Known limitations at 2.0.0

- The test checks only that files and folders exist. It never compares a number.
- One `.arc` and one `.mop` are committed, in `test/mopac2016/`, added with this report. The
  archive-reading scripts have nothing else to be tested against from the repository alone.
- The version was inconsistent: README said 2.0.0, `setup.py` said 1.0.1.
- The Python modules in `BindingInteraction/` are unreachable, and `settings.py` would
  raise `NameError` if it were ever called.
- `MANIFIEST.in` is misspelled and therefore ignored by setuptools.
- The `Makefile` `script` target is indented with spaces and so fails.
- Stage 4 depends on Facio, a non-open-source graphical program, for fragmentation.
