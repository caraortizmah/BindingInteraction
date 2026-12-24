# Building the MHCBI image

The image holds every external program the pipeline runs, except GAMESS. It is built
locally and is never published. Two of the programs it contains are licensed in ways that
forbid redistribution. See `docs/adr/0007-docker-for-the-chemistry-software.md` and
`THIRD-PARTY`.

## First: check that Docker is installed and working

    sudo systemctl start docker
    sudo docker version
    sudo docker buildx version

`docker version` must show both a `Client` and a `Server` part. `docker buildx version` must show a version number. If a command fails, install Docker Engine with the official instructions for the Linux distribution in use, then repeat the check:

https://docs.docker.com/engine/install/

This document does not repeat those instructions, because they differ between distributions and change over time.

Docker commands need administrator rights. On most systems that means writing `sudo`
before each `docker` command below.

The host also needs git and roughly 10 to 15 GB of free disk space. Nothing else.

## Before building

Two programs require registration and must be downloaded by hand:

| Program | File | Where |
| --- | --- | --- |
| VMD 1.9.3, **LINUX_64 Text-mode** build | `vmd-1.9.3.bin.LINUXAMD64.text.tar.gz` | https://www.ks.uiuc.edu/Research/vmd/ |
| UCSF Chimera 1.20, Linux 64-bit | `chimera-1.20-linux_x86_64.bin` | https://www.cgl.ucsf.edu/chimera/ |

The text-mode VMD build is the correct one: the pipeline only ever runs
`vmd -dispdev text` and never opens a window.

Create a directory outside the repository and move both files into it. The build does not create this directory:

    mkdir -p ~/mhcbi-docker
    mv ~/Downloads/vmd-1.9.3.bin.LINUXAMD64.text.tar.gz ~/mhcbi-docker/
    mv ~/Downloads/chimera-1.20-linux_x86_64.bin ~/mhcbi-docker/
    ls -lh ~/mhcbi-docker

If the browser saved the files somewhere other than `~/Downloads`, use that path. The licences of both programs forbid redistribution, and a file outside the repository cannot be committed by accident. Do not unpack or run the files: the build does that.

MOPAC, Dowser, Open Babel and PROPKA are downloaded by the build itself.

## Building

From the root of the repository:

    docker build --build-context downloads=$HOME/mhcbi-docker -t mhcbi:dev docker/

The option `--build-context` gives the build read access to the directory with the two files. If it is left out, or if a file is missing, the build stops at the start and names the file.

## Verifying

    docker run --rm mhcbi:dev bash -c '
      obabel -V
      propka3 --version
      ls /opt/mopac/bin/mopac /opt/chimera/bin/chimera
      which dowser dowser-repeat dowserx
      vmd -dispdev text -e /dev/null < /dev/null | grep "version"'

VMD may print `rlwrap: Command not found.` This is harmless.

## Paths of the programs inside the image

These are the paths the pipeline asks for:

| Program | Path |
| --- | --- |
| MOPAC | `/opt/mopac/bin/mopac` |
| PROPKA | `/usr/local/bin/propka3` |
| VMD | `/usr/local/bin/vmd` |
| Open Babel | `/usr/bin/obabel` |
| Chimera | `/opt/chimera/bin/chimera` |

Dowser is found through `PATH` and needs no path.

## Checksums and newer versions

The Dockerfile records a SHA256 checksum for VMD, Chimera and MOPAC. A checksum is a fingerprint of a file. It has two purposes:

- Security: a file that was modified or damaged is not installed.
- Reproducibility: the image is built from the same files that were tested.

A checksum contains nothing of the software, so publishing it does not distribute the software.

A checksum belongs to one exact file. If a publisher replaces the file, or if a newer version is used, the build stops with this message:

    DIFFERENT CHECKSUM for VMD: vmd-1.9.3.bin.LINUXAMD64.text.tar.gz

**This does not mean that Docker or the installation is broken.** The check did its work.
Proceed as follows:

1. Download the file again from the official page and rebuild. This solves a damaged download.
2. If the message returns, find out whether the publisher released a new file or version.
   If the origin of the file is not certain, stop here and do not install it.
3. If the new file is intended, calculate its checksum:

       sha256sum ~/mhcbi-docker/*

4. Try it without editing the Dockerfile. For VMD:

       docker build --build-context downloads=$HOME/mhcbi-docker \
         --build-arg VMD_FILE=<file name> \
         --build-arg VMD_SHA256=<checksum> \
         -t mhcbi:dev docker/

   For Chimera the names are `CHIMERA_FILE` and `CHIMERA_SHA256`. For MOPAC they are
   `MOPAC_VERSION` and `MOPAC_SHA256`.
5. Run the pipeline test with the new image. A new version can change results. When the test is satisfactory, write the new values in the `ARG` lines of the Dockerfile.

## Running

    docker run -it --rm \
      --user $(id -u):$(id -g) \
      -v $HOME/mhcbi-work:$HOME/mhcbi-work \
      -w $HOME/mhcbi-work \
      mhcbi:dev bash

`--user` keeps files written to the host owned by you rather than by root. Create
`~/mhcbi-work` first; otherwise Docker creates it owned by root. The work directory is mounted at the same absolute path inside and outside the container, because `paths.out` stores absolute paths.

Do not publish ports with `-p`: the pipeline has no network service.

## Security: keep Docker off when it is not in use

Docker is needed only while building or running the image. Anyone who can use its socket, `/run/docker.sock`, effectively has root rights on the host. By default the socket is local and no network port is open.

Turn everything off, including at boot:

    sudo systemctl disable --now docker.socket docker.service containerd.service

Start Docker for a work session:

    sudo systemctl start docker

Stop it afterwards. Stopping `docker.service` alone is not enough, because `docker.socket`
keeps listening and starts Docker again on the next `docker` command:

    sudo systemctl stop docker.socket docker.service containerd.service

Check. All three must be `inactive`, and the last command must print nothing:

    systemctl is-active docker.service docker.socket containerd.service
    sudo ss -lntp | grep -i docker

These commands apply to Docker Engine on a Linux system with systemd. Do not stop
`containerd` if other software on the host uses it.
