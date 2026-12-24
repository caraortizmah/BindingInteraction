# MHCBI image: every external program the pipeline runs, except GAMESS.
#
# Two programs require registration and are not downloaded by this file. Obtain them
# yourself and keep them in one directory outside the repository:
#   VMD      https://www.ks.uiuc.edu/Research/vmd/   (1.9.3, LINUX_64 Text-mode build)
#   Chimera  https://www.cgl.ucsf.edu/chimera/       (1.20, Linux 64-bit installer)
# The Chimera licence requires that a request for a copy be refused and the requester
# referred to the page above, which is why this file does not fetch it.
#
# Build, from the root of the repository, with that directory as "downloads":
#   docker build --build-context downloads=$HOME/mhcbi-docker -t mhcbi:dev docker/
#
# The resulting image must not be published to a registry, shared, or placed where other
# users can run it. The VMD licence permits providing the software only to parties
# registered with the University of Illinois; the Chimera licence prohibits distribution
# or transfer entirely. See docs/adr/0007-docker-for-the-chemistry-software.md.

# Empty stand-in. The --build-context option above replaces it. Without that option the
# build stops at the first check below, with a clear message.
FROM scratch AS downloads

FROM ubuntu:24.04
ENV DEBIAN_FRONTEND=noninteractive

# Versions and checksums. A SHA256 checksum is a fingerprint of a file. It proves that the
# file is the one this Dockerfile was tested with, undamaged and unmodified. It contains
# nothing of the software itself. When a newer version is used, the file name and the
# checksum change together. See "Checksums and newer versions" in docker/README.md.
ARG VMD_FILE=vmd-1.9.3.bin.LINUXAMD64.text.tar.gz
ARG VMD_SHA256=79c5f080f8bd7544cc5b9a56f037ac136ad371b6ee81e26347f0606abda2142c
ARG CHIMERA_FILE=chimera-1.20-linux_x86_64.bin
ARG CHIMERA_SHA256=14e2720c8beb0e705099c09ff29674b8a392034dea8710e6ec094bb4a443b557
ARG MOPAC_VERSION=23.2.6
ARG MOPAC_SHA256=b149caf360e1afa1d611d5b56d3f184f70ebbcb3978cc7084ecb174e92923190
ARG DOWSER_COMMIT=3c29205

# Checks one file and explains the result in plain words. Used for every download below.
COPY --chmod=755 <<'EOF' /usr/local/bin/check-download
#!/bin/sh
# usage: check-download FILE EXPECTED_SHA256 NAME
file="$1"; expected="$2"; name="$3"
if [ ! -f "$file" ]; then
  echo "=================================================================="
  echo "MISSING FILE for $name: $(basename "$file")"
  echo "Docker is working correctly. The file was not found in the"
  echo "downloads directory, or --build-context was not given."
  echo "See 'Before building' in docker/README.md."
  echo "=================================================================="
  exit 1
fi
found=$(sha256sum "$file" | cut -d' ' -f1)
if [ "$found" != "$expected" ]; then
  echo "=================================================================="
  echo "DIFFERENT CHECKSUM for $name: $(basename "$file")"
  echo "  expected: $expected"
  echo "  found:    $found"
  echo "Docker is working correctly. This file is not the one that the"
  echo "Dockerfile was tested with. There are two usual reasons:"
  echo "  1. The download is damaged or incomplete. Download it again."
  echo "  2. The publisher changed the file, or it is a newer version."
  echo "     If it comes from the official page, update the checksum."
  echo "See 'Checksums and newer versions' in docker/README.md."
  echo "=================================================================="
  exit 1
fi
echo "$name: checksum correct"
EOF

# Check the two files first, before the long steps.
RUN --mount=type=bind,from=downloads,target=/downloads \
    check-download "/downloads/$VMD_FILE" "$VMD_SHA256" VMD \
 && check-download "/downloads/$CHIMERA_FILE" "$CHIMERA_SHA256" CHIMERA

# gawk is required: script_joincoorspdb_to_mop.sh calls gawk by name and Ubuntu provides
# mawk as the default awk.
# vim is required: run.sh opens the mutation list in it.
# csh and gfortran are needed to build and run Dowser.
# The last line is for Chimera, which loads OpenGL and Tk even with --nogui.
RUN apt-get update && apt-get install -y --no-install-recommends \
      build-essential gfortran make \
      csh tcsh \
      gawk sed grep coreutils findutils \
      vim \
      git curl ca-certificates \
      python3 python3-pip \
      openbabel \
      libx11-6 libxext6 libfontconfig1 libfreetype6 \
      libgl1 libglu1-mesa libxft2 libxss1 \
 && rm -rf /var/lib/apt/lists/*

# Ubuntu 24.04 marks the system Python as externally managed (PEP 668).
RUN pip3 install --break-system-packages --no-cache-dir propka==3.5.1

# MOPAC, open source. No licence key.
RUN curl -fsSL -o /tmp/mopac.tar.gz "https://github.com/openmopac/mopac/releases/download/v${MOPAC_VERSION}/mopac-${MOPAC_VERSION}-linux.tar.gz" \
 && check-download /tmp/mopac.tar.gz "$MOPAC_SHA256" MOPAC \
 && mkdir -p /opt/mopac \
 && tar xzf /tmp/mopac.tar.gz -C /opt/mopac --strip-components=1 \
 && rm /tmp/mopac.tar.gz

# VMD, text mode, installed to /usr/local/bin/vmd.
RUN --mount=type=bind,from=downloads,target=/downloads \
    mkdir /tmp/vmd \
 && tar xzf "/downloads/$VMD_FILE" -C /tmp/vmd --strip-components=1 \
 && cd /tmp/vmd && ./configure LINUXAMD64 \
 && cd src && make install \
 && cd / && rm -rf /tmp/vmd

# source/dowser_beta.tcl reports its result with tk_messageBox. The text-mode VMD has no
# Tk, so the script would stop there. This prints the message instead.
RUN cat >> /usr/local/lib/vmd/.vmdrc <<'EOF'

# MHCBI: text-mode VMD has no Tk. Print message boxes instead of opening them.
if {[info commands tk_messageBox] eq ""} {
  proc tk_messageBox {args} {
    array set opt {-message ""}
    catch {array set opt $args}
    puts "MESSAGE: $opt(-message)"
    return ok
  }
}
EOF

# Dowser. Its Install script returns success even when the build fails, so the programs
# are checked afterwards.
ENV DOWSER=/opt/dowser DOW_MACH=linux
ENV PATH=${PATH}:/opt/dowser/bin:/opt/dowser/bin/linux
RUN git clone https://github.com/caraortizmah/dowser.git /opt/dowser \
 && cd /opt/dowser && git checkout -q "$DOWSER_COMMIT" \
 && echo linux | ./Install \
 && test "$(ls bin/linux | wc -l)" -eq 15

# Chimera. The answers are: install location, no desktop icon, no command-line link, and
# a final Return.
RUN --mount=type=bind,from=downloads,target=/downloads \
    cp "/downloads/$CHIMERA_FILE" /tmp/chimera.bin \
 && chmod +x /tmp/chimera.bin \
 && printf '/opt/chimera\nno\nno\n\n' | /tmp/chimera.bin \
 && rm /tmp/chimera.bin \
 && test -x /opt/chimera/bin/chimera

WORKDIR /work
