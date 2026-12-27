# ADR 0008: AGPL-3.0, and the handling of third-party components

Status: accepted
Date: 2026-12-24
Revised: 2026-12-24. The image is built locally and not distributed. The Tcl files come from the VMD Dowser plugin, not from the Dowser program
Revised: 2026-12-27. The licence is AGPL-3.0 or any later version, `AGPL-3.0-or-later`. The record did not say whether later versions apply
Revised: 2026-12-27. `source/dowser.tcl` is removed. Only `source/dowser_beta.tcl` stays

## Context

The pipeline is released under GPL-3.0. From 2.1.0 it runs in a container image that each
user builds locally and that is not distributed (ADR 0007). Running in a container makes
deployment on infrastructure reachable over a network more likely than before.

GPL-3.0 obliges anyone who distributes a modified version to publish their changes. It
places no obligation on anyone who runs a modified version as a service without
distributing it. AGPL-3.0 adds that obligation, in section 13, for users who interact with
the program remotely over a network.

Running the pipeline inside a container, or on a cloud machine under one's own control, is
not remote network interaction and is already covered by GPL-3.0. The distinction that
matters is whether a modified MHCBI is offered to others as a service.

The repository also carries material that is not the work of this project.

**VMD Dowser plugin.** `source/dowser.tcl` and `source/dowser_beta.tcl` come from the Dowser plugin for VMD, version 1.1, by Leonardo Trabuco and Emma Falck of the University of Illinois. Comparison with the plugin source shows that `dowser.tcl` differs in one line from the file shipped with VMD 1.9.3, and that `dowser_beta.tcl` is `dowser_gui.tcl` with the graphical interface disabled. The VMD plugins are released under the University of Illinois Open Source License. That licence permits modification and redistribution, provided that the copyright notice, the conditions and the disclaimer are kept.

**Dowser program.** The plugin starts Dowser, a separate program developed in the Hermans laboratory at the University of North Carolina, described in:

    Zhang, L. and Hermans, J. "Hydrophilicity of cavities in proteins."
    Proteins, 1996, 24(4), 433. PMID 9162944.
    DOI 10.1002/(SICI)1097-0134(199604)24:4<433::AID-PROT3>3.0.CO;2-F

The program is not part of this repository. It is installed separately. Its original distribution point, `https://danger.med.unc.edu/hermans/dowser/dowser.htm`, has been unreachable for more than seven years, and the software has been unmaintained for at least as long.

**DFTB3 parameters.** `misc/param_DFTB3/3ob-3-1/` holds the 3OB third-order parameter set
obtained from dftb.org. It is included so that the published calculations can be
reproduced.

## Decision

The licence becomes **AGPL-3.0, or any later version**, replacing GPL-3.0. The change applies to the code of this
project and to nothing else.

A `THIRD-PARTY` file records every component that is not the work of this project, its
origin, its citation and its licence status. The VMD Dowser plugin files and the 3OB parameters are listed
there, and the repository licence does not extend to them.

The VMD Dowser plugin files stay in the repository under their own licence, whose full text is reproduced in `THIRD-PARTY`. `dowser_beta.tcl` is marked there as modified.

The Dowser program is used and cited. Its licence status is recorded as *no licence statement found*, which differs from public domain: material published without a licence remains reserved to its authors by default. The practical risk is minimal for abandoned academic software whose distribution point has been dead for years.

Replacing Dowser is a goal of a later phase, not of 2.1.0. Its being unmaintained is a
technical liability independent of the licensing question.

**Scripts that call the Chimera API.** The UCSF Chimera licence states that any
"Improvements" to the software are subject to the same terms, which prohibit distribution.
This repository distributes Python that imports Chimera's API, in `source/select_waters.py`
and in the template that `mutmaker.sh` generates. The position taken is that these are user
scripts calling a documented interface, contain none of Chimera's code, and are therefore
not Improvements to Chimera. They remain under the repository licence.

One fact narrows the question further: the mutation scripts that `mutmaker.sh` produces are
generated at run time and never distributed. (Corrected 2026-12-27: `select_waters.py` was
scheduled for removal and is kept, see ADR 0006, Revision 1. The position does not change.)

## Alternatives considered

**Remain on GPL-3.0.** Rejected: it leaves no obligation on a party who modifies the
pipeline and offers it as a network service without distributing it, which is the case the
move to containers makes plausible.

**Remove the VMD Dowser plugin files and obtain them from the VMD installation.** Not chosen for now: the licence permits keeping them, and `dowser_beta.tcl` is a modified version that the pipeline needs. `dowser.tcl` is provided by VMD and never loaded from this repository, so it is removed in Part I step 9. (Done 2026-12-27.)

**Remove the DFTB3 parameters and require users to download them.** Rejected: they are
included for reproducibility of published work, and dftb.org already distributes them
freely.

**Relicensing without recording third-party status.** Rejected: a licence change that
implicitly covered files originating elsewhere would be inaccurate.

## Consequences

- `LICENSE` is replaced with the verbatim AGPL-3.0 text obtained from gnu.org. It is not
  transcribed by hand.
- The README statement "This pipeline is an open source tool (GPL-3.0 Licence)" is updated.
- `setup.py` declares `'License :: GNU General Public License v3.0'`, which is not a valid
  classifier in any case. It is corrected in Part I, when `setup.py` is replaced.
- A licence change is user-visible, so it is listed first in the CHANGELOG for 2.1.0.
- Any component added later that is not the work of this project is added to `THIRD-PARTY`
  at the same time, not afterwards.
