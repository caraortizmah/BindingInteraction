# Building the MHCBI image

The image holds every external program the pipeline runs, except GAMESS. It is built
locally and is never published. Two of the programs it contains are licensed in ways that
forbid redistribution. See `docs/adr/0007-docker-for-the-chemistry-software.md` and
`THIRD-PARTY`.

## How the pieces fit

The image is an installed system: the five external programs and nothing else. It holds no
pipeline scripts and no project data. The pipeline is cloned and configured **inside a
container**, in the work directory. The work directory and the results directory belong to
the host and are made visible at the same absolute paths inside. That is what keeps the
results when the container is closed or removed, and it is why `setup.sh` can store absolute paths that mean the same thing on both
sides.

Installing the pipeline inside the container, rather than on the host, is strongly
encouraged. The paths `setup.sh` asks for are then the paths of the programs in the image,
which are fixed and listed below, and the installation cannot pick up a different version
that happens to be on the host.

```mermaid
flowchart TB
    subgraph HOST["On the host computer"]
        direction LR
        DL["~/mhcbi-docker<br/>VMD and Chimera,<br/>downloaded by hand"]
        REPO["A clone of this repository<br/>holding docker/Dockerfile"]
        WORK["~/mhcbi-work<br/>the work directory<br/>~/mhcbi-results<br/>the results directory"]
    end
    DL --> BUILD["docker build<br/>reads the Dockerfile and fetches<br/>MOPAC, Dowser, Open Babel and PROPKA"]
    REPO --> BUILD
    BUILD --> IMG
    subgraph IMG["The image, built once"]
        direction LR
        PR["The five external programs<br/>MOPAC 23.2.6, VMD 1.9.3 with Dowser,<br/>Chimera 1.20, Open Babel 3.1.1, PROPKA 3.5.1"]
        NO["No pipeline scripts,<br/>no project data"]
    end
    IMG --> RUN["docker run<br/>starts a container from the image"]
    WORK -. "made visible at the same<br/>absolute path inside" .-> RUN
    RUN --> CT
    subgraph CT["Inside the container"]
        direction LR
        CL["git clone the repository<br/>into the work directory"]
        IN["./init.sh"]
        SU["./setup.sh<br/>the paths it asks for are<br/>the programs of the image"]
        PRU["mhcbi configure, or ./pre-run.sh<br/>the project and its PDB structure"]
        CL --> IN --> SU --> PRU
    end
    CT --> OUT["Projects are written in the results directory,<br/>tests in the work directory. Both live on the host,<br/>so they survive closing or removing the container"]
```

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

## Testing the installations

A short test that every program does real work, on the short test structure. It takes a few moments. Run it from the root of the repository. The repository is mounted read-only, so the test cannot change it:

    docker run --rm -v "$PWD":/repo:ro mhcbi:dev bash -c '
      mkdir /tmp/t && cd /tmp/t
      cp /repo/source/dowser_beta.tcl /repo/source/prepare_st2.tcl .
      cp /repo/test/1bx2shortened.pdb molecule.pdb
      echo "--- VMD and Dowser"
      vmd -dispdev text -e prepare_st2.tcl < /dev/null 2>&1 | grep -E "MESSAGE|find program"
      echo "--- Chimera"
      printf "from chimera import runCommand as rc\nrc(\"open molecule.pdb\")\nrc(\"swapaa ala #0:7.P\")\nrc(\"write format pdb 0 out.pdb\")\n" > t.py
      /opt/chimera/bin/chimera --nogui --script t.py > chimera.log 2>&1
      grep " P   7" out.pdb | head -2
      echo "--- MOPAC"
      printf "PM7 1SCF\nwater\n\nO 0 1 0 1 0 1\nH 0.96 1 0 1 0 1\nH -0.24 1 0.93 1 0 1\n" > w.mop
      /opt/mopac/bin/mopac w.mop > mopac.log 2>&1
      grep "HEAT OF" w.out
      echo "--- PROPKA"
      propka3 molecule.pdb > propka.log 2>&1
      ls molecule.pka'

Expected result:

| Program | Output |
| --- | --- |
| VMD and Dowser | Three lines `MESSAGE: Dowser did not place any additional water molecules.` This structure has no room for water, so zero is correct |
| Chimera | Two atoms of residue `ALA P   7`. The original residue is `GLU` |
| MOPAC | A heat of formation of about -57.78 kcal/mol, for one water molecule |
| PROPKA | The file `molecule.pka` |

This test shows that the installations work. It does not validate the results of the pipeline.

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

An **image** is the installed system, made once by `docker build`. A **container** is a working session started from it. Closing or removing a container does not affect the image.

| Situation | What to do |
| --- | --- |
| There is no container yet | "First time", once |
| The container exists | "Every time after that" |

`docker ps -a` lists the containers that exist, also the closed ones.

### First time: create the container

Create two directories first. If they do not exist, Docker creates them owned by root:

    mkdir -p ~/mhcbi-work ~/mhcbi-results

| Directory | What it holds |
| --- | --- |
| Work, `~/mhcbi-work` | Clones, installations, the Python environment and the output of the tests |
| Results, `~/mhcbi-results` | The projects, one folder for each |

The names are only defaults. Any other name works, if it is changed in every line below.

Then create the container and open it:

    docker run -it --name mhcbi \
      --user $(id -u):$(id -g) \
      -e HOME=$HOME/mhcbi-work \
      -e MHCBI_RESULTS=$HOME/mhcbi-results \
      -v $HOME/mhcbi-work:$HOME/mhcbi-work \
      -v $HOME/mhcbi-results:$HOME/mhcbi-results \
      -w $HOME/mhcbi-work \
      mhcbi:dev bash

| Part | Meaning |
| --- | --- |
| `docker run` | Create a new container and start it |
| `-it` | Give an interactive terminal |
| `--name mhcbi` | Name the container, so that it can be opened again |
| `--user $(id -u):$(id -g)` | Work as the current user. Files written to the host belong to that user, not to root |
| `-e HOME=...` | Give the programs a home directory they can write to. Inside the container, `~` is the work directory |
| `-e MHCBI_RESULTS=...` | Tell `mhcbi` where to create the projects |
| `-v HOST:CONTAINER` | Make a host directory visible inside the container. Nothing else of the host is visible |
| `-w ...` | Start in that directory |
| `mhcbi:dev` | The image to use |
| `bash` | The program to start: a terminal |

Both directories have the same absolute path inside and outside the container, because `paths.out` stores absolute paths. The prompt may show `I have no name!`. This is harmless: the user number has no name inside the container.

**Keep everything in these two directories.** Files there are on the host and remain. Files written anywhere else exist only inside the container and are lost when it is removed.

A container that was created without the results directory cannot be changed. Remove it with `docker rm mhcbi` and create it again with the command above. Nothing in the work directory is lost.

### First time: clone the repository and install the Python

Inside the container:

    cd ~
    git clone https://github.com/caraortizmah/BindingInteraction.git repo-check
    cd repo-check

Then install the Python and run its checks with the container commands of [`test/README.md`](../test/README.md).

The clone and the Python environment are in the work directory, so they remain when the container is closed or removed. The same clone serves for the Python checks and for `./init.sh`, which copies its scripts to the root of the clone.

### Every time after that: open the existing container

On the host, start Docker and open the container:

    sudo systemctl start docker
    docker start -ai mhcbi

Inside the container, get the latest version and run the checks:

    cd ~/repo-check
    git pull
    source ~/.venvs/mhcbi/bin/activate
    pytest

`git pull` is enough for changes in the code. Repeat the installation only if `pyproject.toml` changed, or if the clone or the environment was deleted. If you use `./setup.sh` or `./pre-run.sh`, run `./init.sh` again after `git pull`, because their copies in the root are not updated by it.

To finish, type `exit` and turn Docker off as described under "Security" below.

### Check a new container

After creating a container, or after installing the Python, check that `mhcbi` finds the programs and creates a project in the results directory:

    mhcbi check
    mhcbi configure --batch --pdb test/1bx2shortened.pdb --name trial
    ls $MHCBI_RESULTS
    rm -r $MHCBI_RESULTS/trial

`mhcbi check` ends with `All required programs are present.`, and `ls` shows the folder `trial`. If a folder with that name exists, `mhcbi configure` stops and does not touch it: use another name. This checks the installation and calculates nothing; the short test of `./setup.sh`, option 2, runs the calculations.

### Projects

`mhcbi configure --pdb structure.pdb` creates the project in the results directory; see "Configuring a project with `mhcbi`" in the [`README`](../README.md). In the container the project is in `$MHCBI_RESULTS`, not in `~/mhcbi-results`, because `~` is the work directory.

With `./pre-run.sh`, give the full path of the results directory when it asks for the to-do work path. `echo $MHCBI_RESULTS` shows it.

### Other commands

| Action | Command |
| --- | --- |
| Remove a closed container | `docker rm mhcbi` |
| List images | `docker images` |
| Remove the image | `docker rmi mhcbi:dev` |

`docker run` is used once for each name. If it reports that the name is already in use, the container exists: open it with `docker start -ai mhcbi`.

For a single task, replace `--name mhcbi` with `--rm`. The container is then removed automatically on `exit`, so it is not in `docker ps -a` afterwards and cannot be opened again. The image and the two directories remain.

Do not publish ports with `-p`: the pipeline has no network service.

### Good practice

- Do not install programs by hand in a container to keep them. Add them to the Dockerfile and build again. A change made by hand is lost with the container and is recorded nowhere.
- Remove containers that are no longer needed. A new one starts in seconds.
- After changing the Dockerfile, build again and open a **new** container. An existing container keeps using the old image.

### Further reading

- Introduction to Docker: https://docs.docker.com/get-started/
- All options of `docker run`: https://docs.docker.com/reference/cli/docker/container/run/
- Host directories in containers: https://docs.docker.com/engine/storage/bind-mounts/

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
