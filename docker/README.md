# Building the MHCBI image

The image is built locally and is never published. Two of the programs it contains are
licensed in ways that forbid redistribution. See
`docs/adr/0007-docker-for-the-chemistry-software.md` and `THIRD-PARTY`.

## Prerequisites on the host

Docker, git, and roughly 10 to 15 GB of free disk space. Nothing else.

## Before building

Two programs require registration and must be downloaded by hand:

| Program | Version | Where |
| --- | --- | --- |
| VMD | 1.9.3, **LINUX_64 Text-mode** build | https://www.ks.uiuc.edu/Research/vmd/ |
| UCSF Chimera | 1.20, Linux 64-bit installer | https://www.cgl.ucsf.edu/chimera/ |

The text-mode VMD build is the correct one: the pipeline only ever runs
`vmd -dispdev text` and never opens a window.

Place both files in a directory outside the repository, referred to below as
`~/mhcbi-docker`. Their licences forbid redistribution, and a file outside the repository
cannot be committed by accident.

## Stage 1: the base image

    docker build -t mhcbi:base docker/

Verify:

    docker run --rm mhcbi:base bash -c '
      obabel -V
      propka3 --version 2>&1 | head -1
      gawk --version | head -1
      python3 --version'

## Stage 2: the chemistry programs

Added by hand first, so that the commands recorded in the Dockerfile are known to work:

    docker run -it --name mhcbi-build -v ~/mhcbi-docker:/downloads mhcbi:base bash

Install MOPAC, VMD, Dowser and Chimera in that order, recording each command. Then add
those commands to the Dockerfile. Do not `docker commit` the build container: a committed
container is not reproducible.

## Running

    docker run -it --rm \
      --user $(id -u):$(id -g) \
      -v $HOME/mhcbi-work:$HOME/mhcbi-work \
      -w $HOME/mhcbi-work \
      mhcbi:dev bash

`--user` keeps files written to the host owned by you rather than by root. The work
directory is mounted at the same absolute path inside and outside the container, because
`paths.out` stores absolute paths.
