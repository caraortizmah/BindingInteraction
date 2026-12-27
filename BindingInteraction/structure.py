"""The coordinate file formats the MHCBI pipeline reads and writes.

Stage 1 of the pipeline runs this file to convert the optimised archive to PDB: see
source/part3.sh. organizer.sh copies it into each project, so it imports nothing from the
package. validate.py reads structures through it. The other shell scripts still do their own
conversions; Python takes them over one at a time (ADR 0013).

Three forms carry the same atoms, and the shell scripts tell them apart by counting
whitespace fields. That is ambiguous: an archive coordinate line and a converted PDB line
both have twelve fields. This module identifies a line by its shape instead.

MOPAC input, `.mop`, nine fields. The element and the PDB label are one token:

      N(ATOM      1  N   LYS A   2) -13.49811056 -15.09545773 -20.63147572

MOPAC archive, `.arc`, twelve fields, because each coordinate carries an optimisation flag:

      N(ATOM      1  N   LYS A   2) -13.49811056 +0 -15.09545773 +0 -20.63147572 +0

PDB. Twelve fields when written by the pipeline's awk, thirteen when written by MOPAC with
`PDBOUT`, which adds the segment identifier `PROT` in columns 73 to 76 and the atomic
partial charge in the temperature-factor column:

    ATOM      1  N   LYS A   2     -13.498 -15.095 -20.631  1.00 -0.67      PROT N

PDB files are read by column, as the format specifies, not by splitting on whitespace.
Charges and segment identifiers are kept when present, which the awk conversion discarded
(D21, D22).
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

MOPAC_LABEL = re.compile(
    r"^\s*(?P<element>[A-Za-z]{1,2})\((?P<inner>(?P<label>ATOM|HETATM)\s+"
    r"(?P<serial>\d+)\s+(?P<rest>[^)]*?))\)\s+(?P<coords>.*)$"
)
FLAGGED = re.compile(r"(-?\d+\.\d+)\s+([+-]\d)")


@dataclass
class Atom:
    """One atom, with everything any of the three forms can carry."""

    serial: int
    name: str
    resname: str
    chain: str
    resseq: int
    x: float
    y: float
    z: float
    element: str = ""
    occupancy: float = 1.00
    charge: float = 0.00
    segment: str = ""
    record: str = "ATOM"
    flags: tuple[str, str, str] = field(default=("", "", ""))
    name_field: str = ""
    label_field: str = ""

    def name_columns(self) -> str:
        """Columns 13 to 16 exactly.

        A PDB read keeps what the file had, because the scripts downstream read by column.
        Otherwise the usual rule: a name of four characters, or one starting with a digit as
        in the older hydrogen naming, begins at column 13; anything else at column 14.
        """
        if self.name_field:
            return self.name_field
        if len(self.name) >= 4 or (self.name and self.name[0].isdigit()):
            return f"{self.name:<4}"
        return f" {self.name:<3}"

    @property
    def pdb_label(self) -> str:
        """The label MOPAC embeds in a .mop or .arc line: columns 1 to 26 of a PDB line.

        A file read keeps its own label text, because MOPAC pads it in its own way and the
        scripts downstream read it with substr.
        """
        if self.label_field:
            return self.label_field
        return (
            f"{self.record:<6}{self.serial:>5} {self.name_columns()} "
            f"{self.resname:>3} {self.chain:1}{self.resseq:>4}"
        )


def _parse_mopac_line(line: str) -> Atom | None:
    found = MOPAC_LABEL.match(line)
    if not found:
        return None
    rest = found.group("rest")
    pieces = rest.split()
    if len(pieces) < 4:
        return None
    name, resname, chain, resseq = pieces[0], pieces[1], pieces[2], pieces[3]
    coords = found.group("coords")
    flagged = FLAGGED.findall(coords)
    if len(flagged) == 3:
        values = [float(v) for v, _ in flagged]
        flags = tuple(f for _, f in flagged)
    else:
        numbers = coords.split()
        if len(numbers) < 3:
            return None
        values = [float(v) for v in numbers[:3]]
        flags = ("", "", "")
    return Atom(
        serial=int(found.group("serial")),
        name=name,
        resname=resname,
        chain=chain,
        resseq=int(resseq),
        x=values[0],
        y=values[1],
        z=values[2],
        element=found.group("element"),
        record=found.group("label"),
        flags=flags,
        label_field=found.group("inner"),
    )


def _parse_pdb_line(line: str) -> Atom | None:
    if not line.startswith(("ATOM", "HETATM")):
        return None
    padded = line.rstrip("\n").ljust(80)

    def number(text: str, default: float) -> float:
        try:
            return float(text)
        except ValueError:
            return default

    return Atom(
        record=padded[0:6].strip(),
        serial=int(padded[6:11]) if padded[6:11].strip() else 0,
        name=padded[12:16].strip(),
        resname=padded[17:20].strip(),
        chain=padded[21:22],
        resseq=int(padded[22:26]) if padded[22:26].strip() else 0,
        x=number(padded[30:38], 0.0),
        y=number(padded[38:46], 0.0),
        z=number(padded[46:54], 0.0),
        occupancy=number(padded[54:60], 1.0),
        charge=number(padded[60:66], 0.0),
        segment=padded[72:76].strip(),
        element=padded[76:78].strip(),
        name_field=padded[12:16],
    )


def detect(path: Path | str) -> str:
    """Return 'mopac' for a .mop or .arc coordinate file, 'pdb' for a PDB file."""
    for line in Path(path).read_text(errors="ignore").splitlines():
        if _parse_pdb_line(line):
            return "pdb"
        if MOPAC_LABEL.match(line):
            return "mopac"
    return "unknown"


def read(path: Path | str) -> list[Atom]:
    """Read any of the three forms. The form is detected, not assumed."""
    atoms: list[Atom] = []
    for line in Path(path).read_text(errors="ignore").splitlines():
        atom = _parse_pdb_line(line) or _parse_mopac_line(line)
        if atom:
            atoms.append(atom)
    return atoms


def write_pdb(
    atoms: list[Atom],
    path: Path | str,
    keep_charges: bool = True,
    keep_segments: bool = True,
) -> None:
    """Write a PDB file by column.

    Charges and segment identifiers are written when the atoms carry them, so a file read
    from MOPAC's PDBOUT keeps what MOPAC computed.
    """
    lines = []
    for atom in atoms:
        charge = atom.charge if keep_charges else 0.00
        segment = atom.segment if keep_segments else ""
        lines.append(
            f"{atom.record:<6}{atom.serial:>5} {atom.name_columns()} "
            f"{atom.resname:>3} {atom.chain:1}{atom.resseq:>4}    "
            f"{atom.x:>8.3f}{atom.y:>8.3f}{atom.z:>8.3f}"
            f"{atom.occupancy:>6.2f}{charge:>6.2f}      "
            f"{segment:<4}{atom.element:>2}"
        )
    Path(path).write_text("\n".join(lines) + "\n")


def write_mopac(
    atoms: list[Atom],
    path: Path | str,
    keywords: str,
    comment: str = "",
    flags: bool = False,
) -> None:
    """Write a MOPAC input. With flags=True each coordinate carries its optimisation flag."""
    lines = [f" {keywords}", comment, ""]
    for atom in atoms:
        head = f"  {atom.element}({atom.pdb_label})"
        if flags:
            marks = [f or "+1" for f in atom.flags]
            body = (
                f"{atom.x:>13.8f} {marks[0]}"
                f"{atom.y:>13.8f} {marks[1]}"
                f"{atom.z:>13.8f} {marks[2]}"
            )
        else:
            body = f"{atom.x:>13.8f}{atom.y:>13.8f}{atom.z:>13.8f}"
        lines.append(head + body)
    Path(path).write_text("\n".join(lines) + "\n")


def arc_to_pdb(source: Path | str, target: Path | str | None = None) -> Path:
    """The conversion that source/arc_to_pdb.sh did until 2.1.0, byte for byte.

    The legacy line was built by awk from the whitespace fields of the archive and writes a
    fixed occupancy of 1.00 and a fixed charge of 0.00, because an archive carries neither.
    This reproduces it exactly. Reading a file that does carry charges keeps them; see
    write_pdb.
    """
    source = Path(source)
    target = Path(target) if target else source.with_suffix(".pdb")
    lines = []
    for raw in source.read_text(errors="ignore").splitlines():
        atom = _parse_mopac_line(raw)
        if not atom:
            continue
        name = raw[15:21]
        lines.append(
            f"ATOM{atom.serial:>7}{name:<2}{atom.resname:>3} "
            f"{atom.chain:1}{atom.resseq:>4}{atom.x:>12.3f}{atom.y:>8.3f}{atom.z:>8.3f}"
            f"  1.00  0.00{atom.element[0]:>12}"
        )
    with target.open("a") as handle:
        handle.write("\n".join(lines) + "\n")
    return target


def _main(argv: list[str] | None = None) -> int:
    """The command line that source/arc_to_pdb.sh had: one archive file, appended as PDB."""
    import sys

    arguments = sys.argv[1:] if argv is None else argv
    if len(arguments) != 1:
        print("It lacks one argument to execute this script")
        print("For instance: python3 structure.py file.arc")
        return 1
    print(f"Executing arc_to_pdb over {arguments[0]}")
    arc_to_pdb(arguments[0])
    return 0


if __name__ == "__main__":
    raise SystemExit(_main())
