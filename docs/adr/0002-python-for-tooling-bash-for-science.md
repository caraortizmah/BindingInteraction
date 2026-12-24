# ADR 0002: Python 3 for tooling, Bash retained for the science scripts

Status: accepted
Date: 2026-12-24

## Context

The pipeline is about 3500 lines of Bash and awk driving external chemistry programs. The
stated direction is for Bash and awk to stop being the base of the pipeline over time,
while this phase remains a minimal upgrade rather than a rewrite.

Three facts shape the choice.

The install and configuration layer (`init.sh`, `install.sh`, `setup.sh`, `pre-run.sh`,
`conf.sh`, `paths.sh`, `pro_paths.sh`, `get_propaths.sh`, about 700 lines) never touches a
structure file. It moves files, asks questions and records paths. It also has to change
regardless, because it currently modifies the git clone.

Every external program path is read from a file with `grep | cut` and expanded unquoted as
a command word. There are 358 unquoted expansions in total.

The structure-prediction tools under consideration for later work, Boltz and ESM, are
Python and PyTorch only, with no plan to change.

## Decision

Python 3 is the language for installation, configuration, requirement checking and all new
code. Standard library only for now: `argparse`, `pathlib`, `shutil`, `subprocess`,
`configparser`. Supported range 3.11 to 3.14.

The 57 science scripts in `source/` stay in Bash and awk for this phase, changed only by
quoting and `set -u`.

One command, `mhcbi`, with subcommands, replaces the eight install and configuration
scripts. The requirement checker is `mhcbi check`.

The Python installer writes `paths.out` and `pro_paths.out` in exactly the format the Bash
scripts already read with `grep "4 " | cut -d':' -f2`. Nothing downstream is aware of the
change, and the rewrite is reversible in one commit.

One Python module owns the structure file format. In this phase it is written and exactly
one script is converted to use it, as proof that the approach works. The other scripts are
not touched.

## Alternatives considered

**Rewrite everything in Python now.** Rejected: it would rewrite the scientific core before
the pipeline can be run even once, so no conversion could be checked against a working
baseline.

**Keep everything in Bash and fix only the mutation bug.** Rejected: it conflicts with the
stated direction away from Bash as the base, and it would leave the injection surface to be
repaired by quoting 358 expansions correctly and indefinitely.

**C for the parts that handle structure files.** Rejected: nothing in this repository's own
code is compute-bound. The heavy numerics are in MOPAC and GAMESS, which are Fortran, and
these scripts reformat text files of 700 to 1600 atoms. Where compiled speed is needed
later, `numpy` and `scipy.spatial` already provide it. C would also add a build system to a
repository whose `Makefile` and `configure` are already broken.

**POSIX `sh` for portability.** Rejected: the project targets Linux only, so it buys
nothing and costs readability.

**`make` as the installer.** Rejected: Makefiles handle interactive prompting and error
reporting worse than Bash does.

## Consequences

- Two languages live in the repository during the transition. A contributor who knows Bash
  but not Python can no longer modify the installer.
- `subprocess` with an argument list passes arguments to the operating system directly.
  There is no shell, so there is nothing to inject into, and quoting stops being something
  that can be forgotten. The allowlist of ADR 0004 then lives in a few functions in one
  file rather than in every script.
- Each Bash script needs a written contract, listing inputs, outputs and exit code, so it
  can be replaced one at a time later. That contract work belongs to this phase.
- Machine-learning dependencies stay out of the core. PyTorch and CUDA pin hard and would
  make the pipeline uninstallable on a cluster node without a GPU. They belong in an
  optional extra and a separate environment.

## Required tests

- The generated `paths.out` and `pro_paths.out` are read correctly by the existing Bash
- Running the installer twice produces the same result and does not fail
- The installer does not modify any file inside the git clone
