"""Structural checks run as a test suite.

These run offline, against the files committed in this directory. They exercise
BindingInteraction.validate, which is also usable from the command line:

    python3 -m BindingInteraction.validate --run <directory> --input <pdb> \\
        --mutations <listm.log> --reference <directory> --formats test/mopac2016

The checks are described in docs/adr/0011-validation-is-structural-not-numerical.md.
They attach to the files the pipeline produces, not to the scripts that produce them, so
they survive the replacement of those scripts by Python.
"""

import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))  # until the package is installed from pyproject.toml

from BindingInteraction import validate  # noqa: E402

ARCHIVE = HERE / "mopac2016"
MUTATIONS = HERE / "listm_test-tmp"


def failures(findings):
    return [f for f in findings if not f.ok and not f.note]


def describe(findings):
    return "\n".join(str(f) for f in failures(findings))


def test_the_archive_evidence_holds_the_three_coordinate_forms():
    """Each form is recognised, the field counts are as documented, and the PDB written
    by MOPAC keeps its segment identifier and its partial charges."""
    findings = validate.check_formats(ARCHIVE)
    assert findings, "no archive evidence found"
    assert not failures(findings), describe(findings)


@pytest.mark.parametrize(
    "reference, source",
    [("si_straight", "3oxsstraight.pdb")],
)
def test_the_straight_reference_set_is_internally_consistent(reference, source):
    """complex = receptor + ligand exactly, every heavy atom and residue of the input is
    conserved, and each variant carries the residue the mutation list names."""
    findings = validate.check_run(HERE / reference, HERE / source, MUTATIONS)
    assert not failures(findings), describe(findings)


def test_the_short_reference_set_is_internally_consistent_apart_from_p06():
    """The short set passes every check except the substitution of P06, which is pinned
    by the test below."""
    findings = validate.check_run(HERE / "si_short", HERE / "1bx2shortened.pdb", MUTATIONS)
    unexpected = [f for f in failures(findings) if "P06" not in f.name]
    assert not unexpected, describe(findings)


def test_the_short_p06_reference_predates_the_mutation_list():
    """A record of a known difference, not an expectation of correctness.

    listm.log names Asp at residue 16 of chain P. test/si_short holds LYS there, from an
    earlier list in which P0n substituted lysine at residue 10+n. test/si_straight agrees
    with the current list. This test fails when the short reference set is replaced, which
    is when it should be deleted.
    """
    findings = validate.check_run(HERE / "si_short", HERE / "1bx2shortened.pdb", MUTATIONS)
    named = [f for f in failures(findings) if f.name.startswith("substitution applied, P06")]
    assert len(named) == 1, describe(findings)
    assert "the list names ASP" in named[0].detail
    assert "the structure holds LYS" in named[0].detail


@pytest.mark.parametrize("reference", ["si_short", "si_straight"])
def test_complex_equals_receptor_plus_ligand(reference):
    """The one invariant that holds for every variant of every set, exactly, per element."""
    findings = validate.check_run(HERE / reference)
    identities = [f for f in findings if f.name.startswith("complex = receptor + ligand")]
    assert identities, "no structures found"
    assert not failures(identities), describe(identities)


def test_the_reference_comparison_reports_a_mismatch():
    """check_against_reference must be able to fail. The two reference sets are different
    molecules, so comparing one with the other has to report differing heavy atoms."""
    findings = validate.check_against_reference(HERE / "si_short", HERE / "si_straight")
    assert findings, "no structures compared"
    assert failures(findings), "comparing two different complexes reported no difference"


def test_a_twelve_field_pdb_is_not_accepted_as_a_mopac_pdb(tmp_path):
    """The committed files all have the documented field counts, so the field-count check
    is exercised here against a file built to be wrong. A MOPAC PDBOUT file has thirteen
    whitespace fields; one whose segment identifier has been blanked has twelve, and a
    script filtering on twelve would silently keep nothing from the real thing."""
    for suffix in ("mop", "arc"):
        source = (ARCHIVE / f"1BX2_P11_2A.{suffix}").read_text().splitlines()[:40]
        (tmp_path / f"broken.{suffix}").write_text("\n".join(source) + "\n")
    lines = []
    for line in (ARCHIVE / "1BX2_P11_2A.pdb").read_text().splitlines()[:40]:
        if line.startswith(("ATOM", "HETATM")):
            line = line.ljust(80)[:72] + "    " + line.ljust(80)[76:]
        lines.append(line)
    (tmp_path / "broken.pdb").write_text("\n".join(lines) + "\n")

    findings = validate.check_formats(tmp_path)
    broken = [f.name for f in failures(findings)]
    assert "broken.pdb has thirteen fields a line" in broken, broken
