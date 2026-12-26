"""Structural checks on a pipeline run, without any external program.

ADR 0011 defines what it means for the pipeline to reproduce the published method: it
builds the molecules the manual describes, and the composition of the result matches the
reference. This module performs that check on files alone, so it runs offline.

Three checks, kept apart because they answer different questions.

`check_run` asks whether one run is internally consistent. It needs no reference. The
complex equals the receptor plus the ligand for every element; the unsubstituted structure
conserves every heavy atom and every residue of the input; each variant carries the amino
acid the mutation list names at the position it names, and every other residue keeps its
heavy atoms.

`check_against_reference` compares the composition of two sets of structures. It is the
comparison recorded in test/structural-comparison.md.

`check_formats` reads the three coordinate forms and confirms that each is recognised for
what it is, that the segment identifier survives and that partial charges are not replaced
by a constant (D21, D22).

Hydrogens are treated apart from heavy atoms throughout. PROPKA assigns protonation, and
its assignment may change between versions, so a difference in hydrogens is reported and a
difference in heavy atoms is a failure.
"""

from __future__ import annotations

import collections
import re
from dataclasses import dataclass
from pathlib import Path

from . import structure

# Heavy-atom composition of each standard residue, backbone included.
# A C-terminal residue carries one additional oxygen, OXT, which is allowed for.
RESIDUE_HEAVY = {
    "GLY": {"C": 2, "N": 1, "O": 1},
    "ALA": {"C": 3, "N": 1, "O": 1},
    "SER": {"C": 3, "N": 1, "O": 2},
    "CYS": {"C": 3, "N": 1, "O": 1, "S": 1},
    "THR": {"C": 4, "N": 1, "O": 2},
    "VAL": {"C": 5, "N": 1, "O": 1},
    "LEU": {"C": 6, "N": 1, "O": 1},
    "ILE": {"C": 6, "N": 1, "O": 1},
    "PRO": {"C": 5, "N": 1, "O": 1},
    "MET": {"C": 5, "N": 1, "O": 1, "S": 1},
    "PHE": {"C": 9, "N": 1, "O": 1},
    "TYR": {"C": 9, "N": 1, "O": 2},
    "TRP": {"C": 11, "N": 2, "O": 1},
    "ASP": {"C": 4, "N": 1, "O": 3},
    "GLU": {"C": 5, "N": 1, "O": 3},
    "ASN": {"C": 4, "N": 2, "O": 2},
    "GLN": {"C": 5, "N": 2, "O": 2},
    "HIS": {"C": 6, "N": 3, "O": 1},
    "LYS": {"C": 6, "N": 2, "O": 1},
    "ARG": {"C": 6, "N": 4, "O": 1},
}

UNSUBSTITUTED = "noW"

# Residue names of solvent. The pipeline removes water by design, so the structure it
# builds is compared with the input without it. Comparing against the raw input counts
# crystallographic water as missing atoms, which is not a comparison of like with like.
SOLVENT = {"HOH", "WAT", "SOL", "DOD", "TIP3"}


@dataclass
class Finding:
    """One check and its outcome, or a measurement reported without a verdict."""

    name: str
    ok: bool
    detail: str = ""
    note: bool = False

    def __str__(self) -> str:
        mark = "note" if self.note else ("pass" if self.ok else "FAIL")
        return f"{mark}  {self.name}" + (f"\n      {self.detail}" if self.detail else "")


@dataclass
class Substitution:
    """One line of the mutation list."""

    tag: str
    resname: str
    resseq: int
    chain: str


def read_mutation_list(path: Path | str) -> list[Substitution]:
    """Read the four columns between the Begin and End markers of listm.log."""
    text = Path(path).read_text(errors="ignore")
    body = text.split("*** Begin", 1)[-1].split("*** End", 1)[0]
    found = []
    for line in body.splitlines():
        parts = line.split()
        if len(parts) != 4:
            continue
        tag, resname, resseq, chain = parts
        if not resseq.isdigit() or len(resname) != 3 or not resname.isalpha():
            continue
        found.append(Substitution(tag, resname.upper(), int(resseq), chain.upper()))
    return found


def element_of(atom: structure.Atom) -> str:
    """The element symbol, taken from the file or from the atom name when absent."""
    if atom.element:
        return atom.element.upper()
    name = atom.name
    if name and name[0].isdigit():
        name = name[1:]
    return name[:1].upper()


def without_solvent(atoms):
    """The atoms that are not water."""
    return [a for a in atoms if a.resname.strip().upper() not in SOLVENT]


def composition(atoms, heavy_only: bool = False) -> collections.Counter:
    """Count atoms by element."""
    counts = collections.Counter(element_of(a) for a in atoms)
    if heavy_only:
        counts.pop("H", None)
    return counts


def by_residue(atoms, heavy_only: bool = False):
    """Composition per residue, keyed by chain and residue number."""
    found = {}
    for atom in atoms:
        element = element_of(atom)
        if heavy_only and element == "H":
            continue
        key = (atom.chain.strip().upper(), atom.resseq)
        name, counts = found.setdefault(key, (atom.resname.upper(), collections.Counter()))
        counts[element] += 1
    return found


def atom_names(atoms, chain: str, resseq: int) -> set:
    """The atom names of one residue."""
    return {
        a.name.strip().upper()
        for a in atoms
        if a.chain.strip().upper() == chain and a.resseq == resseq
    }


def variants(directory: Path | str) -> list[str]:
    """The structure tags present, taken from the complex files."""
    found = sorted(p.name[2:-4] for p in Path(directory).glob("C_*.pdb"))
    return [t for t in found if t != UNSUBSTITUTED] and (
        [UNSUBSTITUTED] + [t for t in found if t != UNSUBSTITUTED]
        if UNSUBSTITUTED in found
        else found
    )


def _parts(directory: Path, tag: str):
    return {k: structure.read(Path(directory) / f"{k}_{tag}.pdb") for k in "CRL"}


def _expected(resname: str, terminal_oxygens: int = 0) -> collections.Counter:
    counts = collections.Counter(RESIDUE_HEAVY[resname])
    counts["O"] += terminal_oxygens
    return counts


def check_run(
    directory: Path | str,
    input_pdb: Path | str | None = None,
    mutation_list: Path | str | None = None,
) -> list[Finding]:
    """Check that one run is internally consistent. No reference set is needed."""
    directory = Path(directory)
    findings: list[Finding] = []
    tags = variants(directory)
    if not tags:
        return [Finding("structures found", False, f"no C_*.pdb in {directory}")]

    present = {}
    for tag in tags:
        parts = _parts(directory, tag)
        present[tag] = parts
        total = composition(parts["C"])
        split = composition(parts["R"]) + composition(parts["L"])
        difference = {e: total[e] - split[e] for e in set(total) | set(split) if total[e] != split[e]}
        findings.append(
            Finding(
                f"complex = receptor + ligand, {tag}",
                not difference,
                "" if not difference else f"differs by {difference}",
            )
        )

    if input_pdb and UNSUBSTITUTED in present:
        source = without_solvent(structure.read(input_pdb))
        built = without_solvent(present[UNSUBSTITUTED]["C"])
        before = composition(source, heavy_only=True)
        after = composition(built, heavy_only=True)
        findings.append(
            Finding(
                "heavy atoms conserved from the input",
                before == after,
                "" if before == after else f"input {dict(before)} against built {dict(after)}",
            )
        )
        chains_before = collections.Counter(
            (a.chain.strip().upper(), a.resseq) for a in source
        )
        chains_after = collections.Counter(
            (a.chain.strip().upper(), a.resseq) for a in built
        )
        lost = set(chains_before) - set(chains_after)
        gained = set(chains_after) - set(chains_before)
        findings.append(
            Finding(
                "residues conserved from the input",
                not lost and not gained,
                "" if not lost and not gained else f"lost {sorted(lost)} gained {sorted(gained)}",
            )
        )
        hydrogens = (
            composition(built).get("H", 0) - composition(source).get("H", 0)
        )
        findings.append(
            Finding(
                "hydrogens added or removed since the input",
                True,
                f"{hydrogens:+d}, assigned by PROPKA and the hydrogen-adding step",
                note=True,
            )
        )

    if mutation_list and UNSUBSTITUTED in present:
        reference_residues = by_residue(present[UNSUBSTITUTED]["C"], heavy_only=True)
        for substitution in read_mutation_list(mutation_list):
            matching = [t for t in tags if t == substitution.tag or t.startswith(substitution.tag + "_")]
            if not matching:
                continue
            tag = matching[0]
            residues = by_residue(present[tag]["C"], heavy_only=True)
            key = (substitution.chain, substitution.resseq)
            if key not in residues:
                findings.append(
                    Finding(f"substitution applied, {tag}", False, f"no residue at {key}")
                )
                continue
            name, counts = residues[key]
            findings.append(
                Finding(
                    f"substitution applied, {tag}",
                    name == substitution.resname,
                    ""
                    if name == substitution.resname
                    else f"the list names {substitution.resname} at {key[0]} {key[1]}, the structure holds {name}",
                )
            )
            if name in RESIDUE_HEAVY:
                # Whether the residue is a C-terminus is read from the data, by the
                # presence of OXT. Deriving it from the oxygen count would make the
                # count agree with itself and check nothing.
                terminal = "OXT" in atom_names(present[tag]["C"], key[0], key[1])
                wanted = _expected(name, 1 if terminal else 0)
                findings.append(
                    Finding(
                        f"substituted residue complete, {tag}",
                        counts == wanted,
                        "" if counts == wanted else f"{dict(counts)} against {dict(wanted)}",
                    )
                )
            changed = [
                k
                for k in set(residues) | set(reference_residues)
                if k != key
                and (
                    k not in residues
                    or k not in reference_residues
                    or residues[k] != reference_residues[k]
                )
            ]
            findings.append(
                Finding(
                    f"no other residue changed, {tag}",
                    not changed,
                    "" if not changed else f"{len(changed)} residues differ: {sorted(changed)[:5]}",
                )
            )
    return findings


def check_against_reference(directory: Path | str, reference: Path | str) -> list[Finding]:
    """Compare two sets of structures on composition. Heavy atoms must match exactly."""
    findings: list[Finding] = []
    for tag in variants(directory):
        for kind in "CRL":
            here = Path(directory) / f"{kind}_{tag}.pdb"
            there = Path(reference) / f"{kind}_{tag}.pdb"
            if not there.exists():
                findings.append(Finding(f"{kind}_{tag} present in the reference", False, str(there)))
                continue
            mine = composition(structure.read(here))
            theirs = composition(structure.read(there))
            heavy = {
                e: mine[e] - theirs[e]
                for e in set(mine) | set(theirs)
                if e != "H" and mine[e] != theirs[e]
            }
            hydrogen = mine.get("H", 0) - theirs.get("H", 0)
            findings.append(
                Finding(
                    f"heavy atoms match the reference, {kind}_{tag}",
                    not heavy,
                    f"hydrogens {hydrogen:+d}" if not heavy else f"differs by {heavy}, hydrogens {hydrogen:+d}",
                )
            )
    return findings


def check_formats(archive: Path | str) -> list[Finding]:
    """Read the three coordinate forms and confirm what each carries."""
    archive = Path(archive)
    findings: list[Finding] = []
    stems = sorted({p.stem for p in archive.glob("*.arc")})
    if not stems:
        return [Finding("archive evidence found", False, f"no .arc in {archive}")]
    for stem in stems:
        paths = {e: archive / f"{stem}.{e}" for e in ("mop", "arc", "pdb")}
        atoms = {}
        for form, path in paths.items():
            if not path.exists():
                findings.append(Finding(f"{stem}.{form} present", False, str(path)))
                continue
            wanted = "pdb" if form == "pdb" else "mopac"
            seen = structure.detect(path)
            findings.append(Finding(f"{stem}.{form} recognised", seen == wanted, f"read as {seen}"))
            atoms[form] = structure.read(path)

        counts = {f: len(a) for f, a in atoms.items()}
        same = len(set(counts.values())) == 1
        findings.append(
            Finding(f"{stem}, the three forms hold the same atoms", same, f"{counts}")
        )

        if "mop" in atoms and "arc" in atoms:
            plain = all(a.flags == ("", "", "") for a in atoms["mop"])
            findings.append(Finding(f"{stem}.mop carries no optimisation flags", plain))
            # Every coordinate of an archive carries a flag, and the flag is not always
            # +0. A partial optimisation marks the atoms it was free to move with +1,
            # and those atoms stay marked in the archive it writes.
            marks = collections.Counter(f for a in atoms["arc"] for f in a.flags)
            findings.append(
                Finding(
                    f"{stem}.arc carries one flag per coordinate",
                    all(len(a.flags) == 3 and all(a.flags) for a in atoms["arc"]),
                    f"{dict(marks)}",
                )
            )
            free = sum(1 for a in atoms["arc"] if a.flags != ("+0", "+0", "+0"))
            findings.append(
                Finding(
                    f"{stem}.arc, atoms free to move",
                    True,
                    f"{free} of {len(atoms['arc'])} marked +1, the rest fixed at +0",
                    note=True,
                )
            )
            lines = [l for l in paths["mop"].read_text().splitlines() if structure._parse_mopac_line(l)]
            widths = collections.Counter(len(l.split()) for l in lines)
            findings.append(Finding(f"{stem}.mop has nine fields a line", set(widths) == {9}, f"{dict(widths)}"))
            lines = [l for l in paths["arc"].read_text().splitlines() if structure._parse_mopac_line(l)]
            widths = collections.Counter(len(l.split()) for l in lines)
            findings.append(Finding(f"{stem}.arc has twelve fields a line", set(widths) == {12}, f"{dict(widths)}"))

        if "pdb" in atoms:
            lines = [l for l in paths["pdb"].read_text().splitlines() if l.startswith(("ATOM", "HETATM"))]
            widths = collections.Counter(len(l.split()) for l in lines)
            findings.append(
                Finding(f"{stem}.pdb has thirteen fields a line", set(widths) == {13}, f"{dict(widths)}")
            )
            segments = {a.segment for a in atoms["pdb"]}
            findings.append(
                Finding(f"{stem}.pdb keeps the segment identifier", segments == {"PROT"}, f"{sorted(segments)}")
            )
            charges = {a.charge for a in atoms["pdb"]}
            findings.append(
                Finding(
                    f"{stem}.pdb keeps the partial charges",
                    len(charges) > 1,
                    f"{len(charges)} distinct values",
                )
            )
    return findings


def report(title: str, findings: list[Finding]) -> int:
    """Print one line a check and return the number that failed."""
    print(f"\n== {title}")
    for finding in findings:
        print(f"  {finding}")
    failed = sum(1 for f in findings if not f.ok and not f.note)
    notes = sum(1 for f in findings if f.note)
    passed = len(findings) - failed - notes
    print(f"  {passed} passed, {failed} failed, {notes} reported without a verdict")
    return failed


def _main(argv: list[str] | None = None) -> int:
    import argparse
    import sys

    parser = argparse.ArgumentParser(description="Structural checks on a pipeline run.")
    parser.add_argument("--run", help="a directory of final structures, such as calculations/final_pdbs")
    parser.add_argument("--input", help="the PDB structure the run started from")
    parser.add_argument("--mutations", help="the mutation list, listm.log")
    parser.add_argument("--reference", help="a directory of reference structures to compare with")
    parser.add_argument("--formats", help="a directory of .mop, .arc and .pdb archive evidence")
    arguments = parser.parse_args(sys.argv[1:] if argv is None else argv)

    failed = 0
    if arguments.run:
        failed += report(
            f"one run is internally consistent: {arguments.run}",
            check_run(arguments.run, arguments.input, arguments.mutations),
        )
    if arguments.run and arguments.reference:
        failed += report(
            f"{arguments.run} against {arguments.reference}",
            check_against_reference(arguments.run, arguments.reference),
        )
    if arguments.formats:
        failed += report(f"file formats: {arguments.formats}", check_formats(arguments.formats))
    if not (arguments.run or arguments.formats):
        parser.print_help()
        return 2
    print(f"\n{failed} checks failed" if failed else "\nall checks passed")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(_main())
