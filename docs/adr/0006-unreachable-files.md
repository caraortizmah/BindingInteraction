# ADR 0006: Unreachable files

Status: accepted
Date: 2026-12-24
Corrected: 2026-12-27, see Revision 1 at the end

## Context

Following every file reference from the real entry points (`init.sh`, `install.sh`,
`setup.sh`, `pre-run.sh`, `conf.sh`, `paths.sh`, `pro_paths.sh`, `clean.sh`,
`uninstall.sh`, `configure`, `test/test_mhcbi.sh`), 62 code files are reachable and 18 are
not.

The method has a known limit: it follows references between files only. A file invoked
directly by a person is unreachable by this test and still in use.

The 18 fall into four groups.

**Cannot work as written.**

| File | Evidence |
| --- | --- |
| `source/script_H_charges_aux.sh` | does not parse: syntax error at line 152. Uses an undefined `$mopac16`. Superseded by `script_H_charges.sh` |
| `source/select_waters.py` | hardcodes a 2018 absolute path, the filename `1BX2_org_geom_chim.pdb` and residues 11-19 |
| `source/script_chimera_waters.sh` | hardcodes a Chimera 1.9 path and calls `1BX2_org_geom_chim.pdb`, which does not exist |
| `BindingInteraction/organizer-sh` | copies `source/SCRIPT_MOPAC_DR1.py`, which does not exist. Superseded by `organizer.sh` with `part1.sh`, `part2.sh`, `part3.sh`. Not named `.sh`, so nothing executes it |

**The repository's own Python.** `BI_module.py`, `settings.py`, `frontdesk.py`,
`__init__.py`, `compiler.py`. No shell script calls any of them. `settings.py` would fail
immediately if called: `main()` is defined as a method inside `class Path` without `self`,
so its `__main__` block raises `NameError`. `compiler.py` runs
`python -m compileall -l ls *.py`, in which `ls` is a stray literal argument.

**Packaging.** `setup.py`, invoked directly rather than by a script, and therefore in use.
Replaced later by `pyproject.toml`.

**Tools invoked by hand.** `exec_dftb_to_inps.sh`, `exec_test_fmo.sh`, `mut_arc_to_pdb.sh`,
`script_addH.sh`, `script_ed_inp.sh`, `script_editingwaters.sh`, `script_single_points.sh`,
`script_sps_opt.sh`. Each is referenced only by `organizer-sh`, which is itself unreachable,
but all eight are in use as standalone tools.

## Decision

The first two groups are deleted, **but not before 2.1.0 proves that MHCBI runs again
without depending on them.** Deletion is the last step of the phase, not an early cleanup,
so that the evidence of independence exists before the files are removed.

This also settles that the repository's Python modules are not the configuration front end.
`mhcbi` is, per ADR 0002.

`setup.py` is kept until `pyproject.toml` replaces it.

The eight hand-invoked tools are kept. They are not dead code; they are undocumented code,
which is a different problem with a different remedy. Each needs an entry in the developer
documentation stating what it does and how it is invoked, so that a later reachability
analysis does not raise them again.

Deletions are made with `git rm`, in a commit of their own, so that one `git revert`
restores them.

## Alternatives considered

**Move everything to an `attic/` folder.** Rejected: the files remain in git history and at
tag `v2.0.0`, so a folder of dead code in the working tree only adds noise.

**Delete all 18.** Rejected: it would include `setup.py` and eight working tools.

**Delete the broken files immediately, before the pipeline runs.** Rejected: nothing would
yet prove the pipeline does not depend on them.

**Keep everything and fix only what breaks.** Rejected: 229 lines of unparseable Bash and
five unreachable Python modules inflate every later step, including the quoting sweep.

## Consequences

- Roughly 700 lines leave the repository at the end of 2.1.0, none of them reachable from
  any entry point and none of them in use as a tool.
- The deletion commit is separate and revertible.
- The eight tools must be documented before the phase closes, or the same analysis will
  flag them again.

## Revision 1, 2026-12-27

The deletion was carried out in 2.2.0, with these differences from the text above.

**`BindingInteraction/__init__.py` is kept.** It was unused when this record was written. Since
then `pyproject.toml` installs the folder as a Python package, which needs this file, and the
version number is written in it. Four of the five Python modules are deleted, not five.

**`source/select_waters.py` and `source/script_chimera_waters.sh` are kept**, as tools run by
hand. The first writes the list of waters that `script_editingwaters.sh` reads, and that tool
is kept too. Their paths and file names have to be edited before use.

**`config_path` and `requirements.txt` are deleted as well.** `./configure` writes
`config_path` when it runs, and `pyproject.toml` replaces `requirements.txt`.

**`configure` and `Makefile` are kept for now.** Their removal is to be discussed for the next
release. They are the installation route of 2019, which `./init.sh` replaced in 2020. `make`
stops with an error since a change of August 2019.

**`setup.py` is already removed**, replaced by `pyproject.toml`.

The tools run by hand, ten with these two, are documented in `docs/developers.md`.
