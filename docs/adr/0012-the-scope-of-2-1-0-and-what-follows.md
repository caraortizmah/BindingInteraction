# ADR 0012: The scope of 2.1.0 and what follows

Status: accepted
Date: 2026-12-26

Extends ADR 0005, which fixed how versions are numbered. This record fixes what goes in
which one.

## Context

The resurrection has produced a great deal in a short time: a reproducible environment, six
new decision records, a fix to a regression that silently emptied the results, two test
systems running end to end, and the measurement that justifies replacing the reference
sets. Alongside it, two Python modules were written as groundwork for the rewrite.

Putting all of that in one minor release would make the release say several different
things at once, and would tie a claim that is already true and testable to work that has
not started.

## Decision

**2.1.0 is one claim: the pipeline runs again.** The 2020 software stack is gone, the
pipeline now runs on the 2026 one, and the structures it builds match the published method.
What it contains:

- `docker/`, the image with the five external programs
- ADRs 0007 to 0012, and the revisions to 0001, 0004, 0006 and 0008
- `source/restore_residue_ids.sh` and its call sites, the fix of ADR 0009
- both test systems running end to end, and `test/structural-comparison.md`
- `docs/project-state.md`, `docs/archive/project-state-2.0.0.md`, `THIRD-PARTY`, the
  changelog and the licence change

Nothing in 2.1.0 changes how the pipeline is invoked. A reader of the 2020 manual can still
follow it.

**2.2.0 is the layout and the Python foundation**, added alongside the shell pipeline, not
in place of it: the working directory holding data only, `structure.py` and `mhcbi.py`
actually called, the reference sets replaced by structures from the current runs, and the
test-harness defects.

**3.0.0 is Python replacing the shell** as the documented way to run the pipeline. That
breaks the commands the papers and the manual describe, so it is a major version.

### The two Python modules

`BindingInteraction/structure.py` and `BindingInteraction/mhcbi.py` are committed and are
part of the 2.1.0 tree, but nothing in the pipeline calls them. They are groundwork, and
the changelog says so. A module that is present is not a released feature; it is released
in the version where something uses it, which is 2.2.0.

They are kept rather than held back because they were written against the real file formats
and validated against the real runs, and because removing and restoring them would lose
that history for no gain.

### The reference sets

`test/si_short` and `test/si_straight` stay in the 2.1.0 tree as the 2020 reference.
`test/structural-comparison.md` records the comparison against them and the case for
replacing them; the replacement itself is 2.2.0 work, because it changes what the project
asserts is correct and that deserves its own release.

## Consequences

2.1.0 can be released as soon as the documents are in order. Its claim is already evidenced
by the two runs of 2026-12-25 and the comparison of 2026-12-26.

Each later release carries one claim as well. Work that does not serve the claim of the
release in progress waits for the next one.
