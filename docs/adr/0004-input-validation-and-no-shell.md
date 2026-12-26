# ADR 0004: Input validation by allowlist, and no shell for external programs

Status: accepted
Date: 2026-12-24
Revised: 2026-12-26. One sentence of the measurement below described the `.arc`
optimisation flags as always `+0`. They are `+0` or `+1`. The field count is twelve either
way, so the decision and its reasoning are unchanged.

## Context

Every external program path is read from `pro_paths.out` with `grep | cut`, then expanded
unquoted as the command word:

    ${VMD} -dispdev text -e prepare_st2.tcl > output_"$iter".log
    ${MOPAC} new_input.mop
    ${PROPKA} $i

Work directories are used the same way, for example `cd $work_dir`. shellcheck counts 358
unquoted expansions across the repository. A path or a structure name containing a space, a
semicolon or a newline changes what is executed.

The user manual already states that PDB structure names must be alphanumeric with no spaces
and no punctuation. That rule is documented and nowhere enforced in code.

## Decision

Validation is by allowlist and fails closed. PDB names, work names and program paths are
checked against an explicit pattern at the point they are read, and anything that does not
match is rejected with a message saying what is wrong and what to do.

External programs are invoked from Python with `subprocess` and an argument list, never
through a shell and never by string concatenation. Arguments are passed to the operating
system directly, so there is no shell to inject into.

The Bash that remains gets `set -u` and correct quoting throughout.

The scope is kept minimal: a simple allowlist first, not a complete input-validation
framework. Resource limits, control-character rejection and structured error reporting go
to the Future list.

## Alternatives considered

**Quoting only, without validation.** Rejected: it protects the shell but still allows an
invalid path to reach an external program and fail confusingly much later.

**A full validation layer now.** Rejected on scope.

**Replacing field counting with column slicing across all scripts now.** Rejected on scope
and on measurement. Across 6225 atoms in the archive evidence, the widest coordinate is 12
characters against a 13-character limit, the most negative coordinate is -59.73 against a
merge threshold of -100, and the highest residue number is 193 against 1000. All 6225 lines
parse correctly. The field counts are also correct rather than accidental: an `.arc`
coordinate line carries an optimisation flag after each coordinate, `+0` or `+1`, giving 12
fields either way; a `.mop` line has no flags, giving 9. The item goes to the Future list, with two real cases recorded
there: a `.mop` with `+1` restraint flags has 12 fields rather than 9, and a MOPAC `PDBOUT`
file has 13 rather than 12.

## Consequences

- Validation lives in a few Python functions in one file, not in 57 scripts.
- A structure name that the manual already forbids is now actually rejected, which may
  surprise a user who had not encountered the rule. The error message must state exactly
  what is allowed.
- Field counting remains in the unconverted scripts. The structural tests of ADR 0001 would
  detect a failure, because dropped atoms break heavy-atom conservation.

## Required tests

- A path containing a space, a semicolon and a newline is rejected, not executed
- A valid name immediately inside each boundary is accepted
- An external program is never invoked through a shell
