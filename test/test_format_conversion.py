"""Checks on the conversions between coordinate formats, all in this one file.

A script that only changes a format is replaced by a function of BindingInteraction/structure.py.
The awk line of the former script is kept in CONVERSIONS, and the function has to write the same
file. A new conversion adds one entry here, not a new test file.
"""

import os
import subprocess
from pathlib import Path

import pytest

from BindingInteraction import mhcbi, structure

ROOT = Path(__file__).resolve().parent.parent
ARCHIVE = ROOT / "test" / "mopac2016" / "1BX2_P11_2A.arc"

# The former script: the function that replaces it, the awk line it had, and a file to convert.
CONVERSIONS = {
    "arc_to_pdb.sh": (
        structure.arc_to_pdb,
        'NF=="12"{printf "ATOM%7d%-2s%3s %1s%4d%12.3f%8.3f%8.3f  1.00  0.00%12s\\n",'
        "$2,substr($0,16,6),$4,$5,$6,$7,$9,$11,substr($1,1,1)}",
        ARCHIVE,
    ),
}


def former(script):
    """What the former script wrote."""
    _, awk, source = CONVERSIONS[script]
    return subprocess.run(["awk", awk, str(source)], capture_output=True, text=True, check=True).stdout


@pytest.mark.parametrize("script", CONVERSIONS)
def test_the_function_writes_the_file_of_the_former_script(script, tmp_path):
    convert, _, source = CONVERSIONS[script]
    expected = former(script)
    assert len(expected.splitlines()) > 700, "the former conversion wrote almost nothing"
    assert convert(source, tmp_path / "out").read_text() == expected


def test_stage_1_runs_the_conversion_in_a_project(tmp_path, monkeypatch):
    """The real scripts in a real project, with a stand-in that copies an archive for MOPAC."""
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.delenv("MHCBI_RESULTS", raising=False)
    program = tmp_path / "program"
    program.write_text(f'#!/bin/bash\ncp "{ARCHIVE}" "${{1%.mop}}.arc"\n')
    program.chmod(0o755)
    arguments = ["configure", "--batch", "--pdb", str(ROOT / "test" / "1bx2shortened.pdb"), "--name", "p"]
    for name in ("mopac", "propka", "vmd", "babel", "chimera"):
        arguments += [f"--{name}", str(program)]
    assert mhcbi.main(arguments) == 0

    work = tmp_path / "mhcbi-results" / "p" / "optimizations"
    (work / "1bx2shortened" / "4th_step").mkdir(parents=True)
    (work / "1bx2shortened" / "4th_step" / "input_OptH.arc").write_bytes(ARCHIVE.read_bytes())
    report = subprocess.run(
        ["bash", "part3.sh", str(work), "1bx2shortened.pdb", str(work), str(program)],
        cwd=work, capture_output=True, text=True, env=os.environ | {"PYTHONPATH": ""},
    )
    built = (work / "output" / "1bx2shortened_noW.pdb").read_text().splitlines()
    dry = [line for line in former("arc_to_pdb.sh").splitlines() if line.split()[3] != "HOH"]
    assert built == dry, report.stdout + report.stderr
