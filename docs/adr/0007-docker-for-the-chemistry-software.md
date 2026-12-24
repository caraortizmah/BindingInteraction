# ADR 0007: Docker for the chemistry software, built locally

Status: accepted
Date: 2026-12-24

## Context

The pipeline drives external chemistry programs that are awkward to install and that have
moved on since 2020. None of them is currently installed. Reconstructing
that environment by hand produces knowledge that is not recorded anywhere, which is how the
present situation arose.

The archive evidence records the working environment of April 2020:

| Program | Version in use in 2020 |
| --- | --- |
| MOPAC | MOPAC2016, Version 20.119L, licence lapsed about 2021-04-29 |
| UCSF Chimera | 1.13.1 |
| Open Babel | 2.x at `/usr/bin/babel`; 3.1.1 also present but not configured |
| VMD | `/usr/local/bin/vmd` |
| PROPKA | 3.1 at `/home/caom/bin/propka31` |
| GAMESS | not configured, `no-gamess` |

## Decision

A `Dockerfile` is kept in the repository. The image is **built locally** from components
obtained separately. The image is not published and not distributed.

The split between host and container:

**On the host, and nothing more:** Docker Engine, `git`, and disk space.

**Obtained by hand before building**, because they need registration and a Dockerfile
cannot fetch them: the VMD tarball, and the Chimera installer. These are kept in a
directory outside the repository, so that they cannot be committed by accident, and are
supplied to the build from there.

**Inside the container:** everything the pipeline invokes, plus its build dependencies.
Two are easy to miss and fail confusingly:

- **`gawk`.** `script_joincoorspdb_to_mop.sh` calls `gawk` by name. Debian and Ubuntu
  provide `mawk` as the default `awk`, so the script fails without `gawk` installed.
- **`vim`.** `run.sh` opens `mutations/listm.log` in vim. Minimal change means installing
  it rather than rewriting that step.

**The rule that makes it work:** the work directory is mounted at the same absolute path
inside and outside the container, because `paths.out` stores absolute paths.

The open-source MOPAC needs no licence and no key, so nothing about MOPAC constrains the
image. The registration requirement applies only to VMD and Chimera, and only to obtaining
them, not to running them.

## Alternatives considered

**Native installation only.** Rejected: it repeats the situation this project is recovering
from, in which the working environment existed on one machine only and was lost.

**A published, ready-to-run image.** Rejected: VMD and Chimera are licensed in ways that
restrict redistribution. A locally built image keeps nearly all the benefit and raises no
licensing question.

**Pipeline on the host, only the chemistry in the container.** Not chosen now. The route is
recorded because it needs no pipeline change at all: a small wrapper script on the
host that runs `docker run` and passes its arguments through, with that wrapper's path
written into `pro_paths.out`. The pipeline only ever calls `${MOPAC} file`, so it would not
notice. Future list.

**Conda instead of a container.** Partly complementary: the open-source MOPAC is available
through conda, and that may be the simplest way to install it inside the image. Conda alone
does not cover VMD, Dowser or Chimera.

## Consequences

- The Dockerfile becomes the installation documentation, and it is testable: if it builds,
  the instructions are correct. This is the main benefit and it is worth more than the
  convenience.
- The README's prerequisites shrink to Docker, git and disk space.
- A user without the VMD and Chimera downloads cannot build a complete image. The
  Dockerfile must fail with a clear message saying which file is missing and where to get
  it.
- The container is not on the critical path. If it proves troublesome, native installation
  still works and the phase still finishes.
- **Two of the licences forbid distributing the image, and this is a requirement rather
  than a preference.** The VMD licence permits providing the software only to parties
  registered with the University of Illinois (clause 4). The UCSF Chimera licence
  prohibits distributing or transferring the software, or any improvement to it, to third
  parties without prior written permission (clause 2), and requires that a request for a
  copy be refused and the requester referred to the UCSF page (clause 3). The image is
  therefore never pushed to a registry, shared with a colleague, or placed on shared
  infrastructure where other users could run it.
- The Dockerfile's design already satisfies the Chimera referral requirement, because it
  instructs the user to obtain Chimera themselves rather than fetching it. The Dockerfile
  states this in a comment so the reason is not lost.
