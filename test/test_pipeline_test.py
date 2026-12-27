"""Checks on where test_mhcbi.sh works, with stand-ins for the pipeline scripts.

The test used to work in test/workdir_test, inside the installation. It works in
~/mhcbi-test, outside it (ADR 0013), and writes nothing beside the scripts.
"""

import subprocess
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parent / "test_mhcbi.sh"
CONF = SCRIPT.parent.parent / "BindingInteraction" / "conf.sh"
NAME = "1bx2shortened"


@pytest.fixture
def installation(tmp_path):
    """The files test_mhcbi.sh reads, and stand-ins that calculate nothing."""
    root = tmp_path / "MHCBI"
    files = {
        "pro_paths.log": "GAMESS path : no-gamess\n",
        "conf.sh": CONF.read_text(),
        "misc/parameters": "",
        f"test/{NAME}.pdb": "structure\n",
        "test/listm_test-tmp": "substitutions\n",
        "test/si_short/C_noW.inp": "gamess\n",
        "test/test_mhcbi.sh": SCRIPT.read_text(),
        "source/get_propaths.sh": "cp pro_paths.log pro_paths.out\n",
        "source/organizer.sh": "",
        "source/run_mhcbi.sh": "mkdir calculations/final_pdbs\n",
        "source/tester.sh": "",
        "source/prepare.tcl": "",
        "source/fmoexemaker.sh": "touch exec_fmo.sh\n",
        "source/run_mhcbifmo.sh": "",
    }
    for name, text in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("#!/bin/bash\n" + text if name.endswith(".sh") else text)
    (root / "source" / "get_propaths.sh").chmod(0o755)
    return root


def run_test(installation, tmp_path, answers, **variables):
    return subprocess.run(
        ["bash", "test_mhcbi.sh"], cwd=installation / "test", input=answers, text=True,
        capture_output=True, env={"PATH": "/usr/bin:/bin", "HOME": str(tmp_path), **variables},
    )


def tree(root):
    return sorted(str(path.relative_to(root)) for path in root.rglob("*"))


def test_it_works_outside_the_installation(installation, tmp_path):
    before = tree(installation)
    report = run_test(installation, tmp_path, "y\n1\ny\n")
    project = tmp_path / "mhcbi-test" / NAME
    assert tree(installation) == before, "the test wrote beside the scripts"
    assert (project / f"{NAME}.pdb").read_text() == "structure\n"
    assert (project / "mutations" / "listm.log").read_text() == "substitutions\n"
    assert (project / "pro_paths.out").read_text() == "GAMESS path : no-gamess\n"
    assert (project / "fmo-calculations" / "fmo_molecules" / "C_noW.inp").is_file()
    assert (project / "paths.out").read_text().splitlines()[2:7] == [
        f"1 :{installation}", f"2 :{installation / 'test'}", f"3 :{NAME}.pdb",
        f"4 :{tmp_path / 'mhcbi-test'}", f"5 :{NAME}",
    ]
    assert "No such file" not in report.stderr, report.stderr


def test_another_directory_can_be_given(installation, tmp_path):
    run_test(installation, tmp_path, "y\n1\nn\n", MHCBI_TEST=str(tmp_path / "other"))
    assert (tmp_path / "other" / NAME / "paths.out").is_file()
    assert not (tmp_path / "mhcbi-test").exists()


@pytest.mark.parametrize("answer, kept", [("n", True), ("y", False)])
def test_previous_results_are_deleted_only_after_a_yes(installation, tmp_path, answer, kept):
    result = tmp_path / "mhcbi-test" / NAME / "result"
    other = tmp_path / "mhcbi-test" / "3oxsstraight" / "result"
    for path in (result, other):
        path.parent.mkdir(parents=True)
        path.write_text("hours of work\n")
    run_test(installation, tmp_path, f"y\n1\n{answer}\nn\n")
    assert result.exists() == kept
    assert other.exists()


GAMESS = [("no-gamess", False), ("/opt/gamess/rungms", True)]


@pytest.mark.parametrize("gamess, copied", GAMESS)
def test_the_dftb3_parameters_follow_gamess_in_the_test(installation, tmp_path, gamess, copied):
    """Only the FMO stage in GAMESS reads misc/, which is 76.7 MB (D43)."""
    (installation / "pro_paths.log").write_text(f"GAMESS path : {gamess}\n")
    run_test(installation, tmp_path, "y\n1\nn\n")
    assert (tmp_path / "mhcbi-test" / NAME / "misc" / "parameters").exists() == copied


@pytest.mark.parametrize("gamess, copied", GAMESS)
def test_the_dftb3_parameters_follow_gamess_in_a_project(installation, tmp_path, gamess, copied):
    """The same for a project set up with pre-run.sh, which runs conf.sh."""
    (installation / "pro_paths.log").write_text(f"GAMESS path : {gamess}\n")
    (installation / "paths.log").write_text(
        f"PDB path : {installation / 'test'}\nPDB name : {NAME}.pdb\n"
        f"Work path : {tmp_path}\nWork name : project\n"
    )
    (installation / "paths.sh").write_text("")
    subprocess.run(["bash", "conf.sh"], cwd=installation, input="y\n", text=True,
                   capture_output=True)
    assert (tmp_path / "project" / "source" / "tester.sh").is_file()
    assert (tmp_path / "project" / "misc" / "parameters").exists() == copied
