# MHCBI base image.
#
# This is stage 1 of two. It holds every dependency that installs predictably.
# MOPAC, VMD, Dowser and Chimera are added on top, and the commands that work are
# recorded here afterwards. See docker/README.md.
#
# VMD and UCSF Chimera require registration and cannot be downloaded by this file.
# Obtain them yourself:
#   VMD      https://www.ks.uiuc.edu/Research/vmd/        (LINUX_64 Text-mode build)
#   Chimera  https://www.cgl.ucsf.edu/chimera/            (version 1.20)
# The Chimera licence requires that a request for a copy be refused and the requester
# referred to the page above, which is why this file does not fetch it.
#
# The resulting image must not be published to a registry, shared, or placed where other
# users can run it. The VMD licence permits providing the software only to parties
# registered with the University of Illinois; the Chimera licence prohibits distribution
# or transfer entirely. See docs/adr/0007-docker-for-the-chemistry-software.md.

FROM ubuntu:24.04
ENV DEBIAN_FRONTEND=noninteractive

# gawk is required, not optional: script_joincoorspdb_to_mop.sh calls gawk by name and
# Ubuntu provides mawk as the default awk.
# vim is required: run.sh opens the mutation list in it.
# csh and gfortran are needed to build Dowser.
# The X libraries are the reduced set: the text-mode VMD build needs no OpenGL, but
# Chimera links against X even with --nogui.
RUN apt-get update && apt-get install -y --no-install-recommends \
      build-essential gfortran make \
      csh tcsh \
      gawk sed grep coreutils findutils \
      vim \
      git curl ca-certificates \
      python3 python3-pip \
      openbabel \
      libx11-6 libxext6 libfontconfig1 libfreetype6 \
 && rm -rf /var/lib/apt/lists/*

# Ubuntu 24.04 marks the system Python as externally managed (PEP 668).
RUN pip3 install --break-system-packages --no-cache-dir propka

WORKDIR /work
