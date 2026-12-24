# ADR 0003: The classic path is the temporary default; new methods are added as options

Status: accepted
Date: 2026-12-24
Revised: 2026-12-24. Chimera 1.20 was tested and is the version in use

## Context

Two stages of the pipeline will have alternatives:

| Choice | Current | Possible later |
| --- | --- | --- |
| Where the structure comes from | one solved crystal PDB | Boltz or ESM prediction |
| How a variant is made | Chimera rotamer swap, Dunbrack library | predicted structure per sequence |

The Chimera rotamer path produced the published results. A structure predictor re-folds the
complex, while `swapaa` keeps the backbone fixed and swaps a rotamer. These produce
different geometries, so a predictor is a scientific change and not a drop-in replacement.

The rotamer swap runs inside Chimera through `chimera --nogui --script`, so the script
executes in the interpreter Chimera ships with. The interpreter version of the host system
is therefore not involved, and no Python 2.7 installation is required on the machine.

The version of Chimera used in 2020 was 1.13.1. That version is not required and may no
longer be installable. Which Chimera version can be installed and used now is an open
question to be settled by testing, not by preference.

## Decision

The classic and simplest path is the default and must keep working. New methods are added
beside it as named options. When a new method has been validated against the classic one,
it is promoted to default and the classic path becomes an explicitly named option.

The current default is therefore temporary by design. It is expected to become an archive
option once alternatives exist.

Applied now, at no behavioural cost: the two choices above are given option names in the
command-line interface, each with a single valid value, the classic one, as the default.
Adding a second value later is then not a breaking change for users.

A currently installable version of Chimera is used. Going back to the 2020 version is not a
goal and may not be possible. The choice between Chimera and ChimeraX is made on
pragmatic grounds, by what installs and runs the existing `swapaa` scripts with the least
change, and is recorded when tested.

## Alternatives considered

**Migrate to ChimeraX in this phase, on principle.** Rejected: it would change the
geometry-generating step in the same phase that is meant to prove the legacy still works,
making a failure impossible to attribute.

**Pin to Chimera 1.13.1.** Rejected: that version may not install on a current Linux, and
reproducing a 2020 machine is not a goal of this phase.

**Add the options only when a second implementation exists.** Rejected: it would change the
meaning of commands already in users' hands. Naming them now costs a few lines of
`argparse`.

## Consequences

- Chimera, in some version, must be installed to validate stage 2. It is one of the five
  required programs.
- UCSF Chimera 1.20 is the version in use. It installs in the Docker image, and `swapaa` with the Dunbrack library runs with `--nogui --script` on the short test structure. The scripts of the pipeline itself are tested in step A2.
- Documentation must not describe the classic path as obsolete while it is the default.
- When a predictor is added, this ADR is superseded.
