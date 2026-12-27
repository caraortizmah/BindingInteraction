# ADR 0005: Version numbering

Status: accepted
Date: 2026-12-24
Revised: 2026-12-26. ADR 0012 fixes what 2.1.0 contains. The installation procedure does
not change in 2.1.0 after all: the shell entry points are untouched and only the route to
the external programs is new, which is the Docker image. The departure from semantic
versioning described below therefore applies to the releases that follow, not to this one.
The requirement that the README describe the installation clearly is met by its Installing
section.
Revised: 2026-12-27. The one place where the version is written is `__version__` in
`BindingInteraction/__init__.py`. `pyproject.toml` reads it from there.

## Context

The repository disagreed with itself. `README.md` announced "MHCBI 2.0.0", `setup.py`
declared `version='1.0.1'`, and the Python docstrings said `BindingInteraction -v1.0.1`.
No tags existed, so nothing recorded which version was released.

## Decision

The README is the authority. The state of the repository before this upgrade is the legacy
state and is tagged `v2.0.0`:

    git tag -a v2.0.0 -m "Legacy state as described in README, before the 2026 upgrade"

This phase lands as **2.1.0**. The changes are an upgrade rather than a redesign, and a
sequence of 2.x releases arrives at 3.0.0 more naturally than declaring it now.

This departs from a strict reading of semantic versioning, since the installation procedure
changes in a way users must follow. The departure is deliberate, and the README must
therefore describe the new installation procedure clearly for 2.1.0.

After this phase there is exactly one place where the version is written. Which place is
decided in the packaging step with `pyproject.toml`.

## Alternatives considered

**3.0.0.** A strict reading of semantic versioning: the install procedure is a breaking
change for users. Rejected in favour of the reasoning above.

**Continuing from 1.0.1.** Rejected: the README has announced 2.0.0 publicly, and both
publications refer to the released pipeline.

## Consequences

- `v2.0.0` is the point any change in this phase is compared against, with
  `git diff v2.0.0`.
- Because the version increment understates the user-visible change, the CHANGELOG entry
  for 2.1.0 must state the new installation procedure first and plainly.
