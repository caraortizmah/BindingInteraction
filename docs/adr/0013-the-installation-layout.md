# ADR 0013: The installation layout

Status: accepted
Date: 2026-12-26
Revised: 2026-12-27. The configuration file is `~/.config/mhcbi.json`. Paths under the home
directory are written with `~`. Until this date the code wrote one file for each project.
The copies of the scripts stay until 3.0.0, not only until the layout changes: they are
0.65 MB, and removing them means rewriting 38 copy lines in 17 scripts, 41 in `organizer.sh`
and every call between them, in scripts that Python will replace.
A project is created directly in the results directory. The work directory holds the clone, the
installation and the output of the tests. The names of the directories are defaults and not
fixed: `docker run` mounts them and states the results directory in `MHCBI_RESULTS`. An existing
project is changed only when the user asks for it.

Closes open question 24. Extends ADR 0002, which chose Python for tooling and kept Bash for
the science scripts, and ADR 0007, which put the chemistry programs in a locally built
image.

## Context

The pipeline is installed by `./init.sh`, which copies the repository into a chosen
directory and runs from there. The work of a project is then written beside that copy, so
code and results share one tree. Measured on the two runs of 2026-12-25: a short run is
89 MB and a straight run 125 MB, of which 76.7 MB in 226 files is `misc/param_DFTB3/3ob-3-1/`,
parameters for a method that is out of scope by D19, and 650 KB is 67 scripts copied 150
times into 16 directories. The results themselves are 12 MB and 48 MB.

Three host directories are already in use and have distinct roles:

| Directory | What it holds |
| --- | --- |
| `~/mhcbi-docker` | the VMD and Chimera installers, downloaded by hand because both require registration. The image build reads only these two from it |
| `~/mhcbi-work` | where the container operates. The repository is cloned there, for example `~/mhcbi-work/repo`, and installed there, for example `~/mhcbi-work/MHCBI` |
| `~/mhcbi-results` | the results of runs, outside the clone and outside the installation |

`BindingInteraction/mhcbi.py` already implements part of an answer: it treats the clone as
read only, refuses a work directory inside it, defaults to `~/mhcbi-work`, records its
answers as JSON and writes `paths.out` and `pro_paths.out` in the legacy format. That code
was written while this question was recorded as open, so the repository stated that the
decision did not exist while the decision was being executed. This record removes that
discrepancy.

## Decision

**The Python package installs the Python, and nothing else.** `pip install`, and in time a
release on PyPI, delivers the Python modules and the `mhcbi` command. The shell pipeline is
installed as it is installed today, by `./init.sh` from a clone of the repository. An
installer run from the package obtains that clone and then uses the existing route.

**`./init.sh` is kept and keeps working.** It is the only installation path proven to
produce a working pipeline, and every script it installs is reused. The release in which
it is gone is 3.0.0, which is distant.

**The three directories keep their roles**, and each is offered as a default inside the
container. The user may put the results directory anywhere; the other two have fixed
meanings.

**A project's work is written outside the clone and outside the installation.** Results are
generated data. Writing them where the code lives is what produced a tree in which 76.7 MB
of out-of-scope parameters outweighs the results, and it is also how the short-test results
of 2026-12-25 were lost, to a test that deleted its own working directory.

**Configuration is one file for each user, in JSON**, holding the paths of the five
external programs and the default results directory, and reconfigurable at any time.
`paths.out` and `pro_paths.out` continue to be generated into the project in the format the
shell scripts parse, unchanged (D8).

**The container is optional and encouraged.** The chemistry programs install cleanly in it
and awkwardly on a host. Results are written to the host, so that they survive the
container; a test is the exception, because its output is discarded.

**The copies of the pipeline's own scripts stay for now.** The shell scripts run from the
project directory and expect their neighbours there, so the copying of `source/` continues
while the shell is in charge, and it ends when the layout changes.

**The parameter set is different, and is conditional from now.** `misc/param_DFTB3/3ob-3-1/`
is read only by the FMO stage in GAMESS. It is copied into a project when GAMESS is
configured, and left where it is when GAMESS is not. Configuring GAMESS later copies it,
because the installer is repeatable.

**Nothing replaces anything at a stroke.** The Python grows beside the shell and takes
functions from it one at a time, while the shell keeps working throughout. Shell is
converted where there is a reason to convert it, and left alone where there is not.

## Alternatives considered

**Ship the shell scripts inside the Python package.** Rejected. It would make the package
the source of the pipeline and put it in competition with `./init.sh`, which is the route
that works. The package would also have to be republished for every change to a script.

**Replace `./init.sh` now.** Rejected. It is the only installation path with evidence
behind it, the publications describe the commands it produces, and replacing it is the
definition of 3.0.0.

**One directory for everything.** Rejected. It is the arrangement being left: it mixes
licensed installers, code and results, and it is how results were lost.

**Copying the parameter set unconditionally, and removing it with the scripts later.**
Rejected. It is 76.7 MB in 226 files against 12 to 48 MB of results, the condition is one
line, and the value that decides it is already recorded by the installer.

**Per-project configuration of which programs to use.** Rejected for now, and recorded as
future work. It becomes interesting when there is a second choice to make, such as another
MOPAC version or another protonation program. One choice does not need a mechanism.

## Consequences

The installer is written against a known layout, so step 1 and the layout step can proceed.

`docker/README.md` documents one mounted directory, the work directory, and says to keep
results there. A second mount for the results directory belongs with the layout step, so
that results land where they belong rather than being moved afterwards.

The duplication of the pipeline's own scripts is not removed by this record. It is removed
by the step that stops the copying. The parameter set no longer travels with a project that
cannot use it, which is the larger part of the measurement above.
