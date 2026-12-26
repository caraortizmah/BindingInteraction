# Changelog

All notable changes to the MHCBI pipeline are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html),
with one documented departure recorded in `docs/adr/0005-version-numbering.md`.

## [Unreleased]

### Added

- `docs/project-state.md`, recording where the project stands, the decisions in force and
  the plan, so that the repository alone is enough to resume work
- Architecture decision records in `docs/adr/`, numbered 0001 to 0011
- `THIRD-PARTY`, recording the origin, citation and licence status of components that are
  not the work of this project: the VMD Dowser plugin files and the DFTB3 3OB parameter set
- `docker/`, a Dockerfile and instructions for an image with the five required external programs: MOPAC 23.2.6, VMD 1.9.3 with Dowser, UCSF Chimera 1.20, Open Babel 3.1.1 and PROPKA 3.5.1. It is built locally and not distributed
- `docs/archive/project-state-2.0.0.md`, a findings report recording what 2.0.0 was: the
  environment that last worked, program versions, file formats as actually used, the
  reference calculation and its numbers, and measurements of the code
- `test/mopac2016/`, frozen archive evidence from the last MOPAC2016 runs of April 2020:
  the input, the archive output and the MOPAC-written PDB, with a README recording their
  provenance and the reference heat of formation. Nothing in that folder is run or
  regenerated

### Verified

- **The short test reproduces the 2020 structures.** Every heavy atom count matches the
  reference set `test/si_short`, the receptor matches including its hydrogens, and
  complex = receptor + ligand holds exactly. One hydrogen differs, on HIS 12 of the peptide,
  because PROPKA 3.5.1 protonates it where PROPKA 3.1 did not. The structural criteria of
  ADR 0001 are met. The energies have not yet been compared. See
  `docs/adr/0010-propka-version-and-the-protonation-of-his-p-12.md`

### Changed in the plan

- **Validation is structural, not numerical.** Comparing energies across a change of
  program generation mixes two parameterisations and cannot be given a meaning: the same
  complex differs by 30 and 165 kcal/mol between the 2020 and 2026 geometries, while the
  identical geometry differs by 0.164 per cent between the two MOPAC versions. The test now
  checks that the pipeline builds the molecules the manual describes and that the
  composition matches the reference. See
  `docs/adr/0011-validation-is-structural-not-numerical.md` and
  `test/structural-comparison.md`

### Fixed

- **The substitutions produced nothing, and could have named the wrong residues.** Open
  Babel 3 relabels the chains and renumbers the residues of a joined molecule, so the
  peptide lost chain P and its numbering when the Dowser waters were merged. Open Babel 2,
  used until 2020, preserved both. `source/restore_residue_ids.sh` restores them after the
  join. See `docs/adr/0009-restore-identifiers-after-the-open-babel-join.md`

### Changed

- **Licence changed from GPL-3.0 to AGPL-3.0.** Components that are not the work of this
  project are recorded in `THIRD-PARTY` and are not covered by it
- `THIRD-PARTY` and ADR 0008 corrected: `source/dowser.tcl` and `source/dowser_beta.tcl` come from the VMD Dowser plugin, under the University of Illinois Open Source License. The licence text is now included
- ADR 0001 revised: the MOPAC2016 licence lapsed around 2021-04-29, so the project moves to
  the open-source MOPAC and the archived outputs become the numerical reference
- ADR 0004 revised: the field-counting risk was overstated. Measurement shows comfortable
  headroom, and the item moves to the Future list
- ADR 0006 revised: eight scripts previously called unreachable are maintainer tools, kept

## [2.0.0] - 2026-12-24

The state of the pipeline as described in the README before the 2026 upgrade, tagged
`v2.0.0` so that later work can be compared against it. No code was changed to produce this
tag; it records a state that already existed.

Applications of this pipeline are published in:

- Ortiz-Mahecha, C.A., Bohorquez, H.J., Agudelo, W.A., Patarroyo, M.A., Patarroyo, M.E. and
  Suarez, C.F. "Assessing peptide binding to MHC II: An accurate semi-empirical quantum
  mechanics-based proposal." Journal of Chemical Information and Modeling, 2019, 59(12),
  5148-5160. DOI: 10.1021/acs.jcim.9b00672
- Ortiz-Mahecha, C.A., Agudelo, W.A., Patarroyo, M.A., Patarroyo, M.E. and Suarez, C.F.
  "MHCBI: a pipeline for calculating peptide-MHC binding energy using semi-empirical
  quantum mechanical methods with explicit/implicit solvent models." Briefings in
  Bioinformatics, 2021, 1-8. DOI: 10.1093/bib/bbab171
