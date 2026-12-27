"""`./init.sh` copies the scripts to the root of the clone and leaves the clone unchanged."""

import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = (
    "clean.sh", "conf.sh", "install.sh", "paths.sh",
    "pre-run.sh", "pro_paths.sh", "setup.sh", "uninstall.sh",
)


@pytest.fixture
def clone(tmp_path):
    """Only the files that init.sh and clean.sh use."""
    root = tmp_path / "clone"
    (root / "BindingInteraction").mkdir(parents=True)
    (root / "test").mkdir()
    shutil.copy2(ROOT / "init.sh", root)
    for name in SCRIPTS:
        shutil.copy2(ROOT / "BindingInteraction" / name, root / "BindingInteraction")
    return root


def run(clone, script, answer=""):
    subprocess.run(["bash", script], cwd=clone, input=answer, text=True, check=True, capture_output=True)


def contents(clone):
    return {path.relative_to(clone): path.read_bytes() for path in clone.rglob("*") if path.is_file()}


def test_init_leaves_the_clone_unchanged_and_clean_removes_the_copies(clone):
    before = contents(clone)
    run(clone, "init.sh", "y\n")
    after = contents(clone)
    assert {path: after.get(path) for path in before} == before
    assert {str(path) for path in after.keys() - before.keys()} == set(SCRIPTS)
    run(clone, "clean.sh")
    assert contents(clone) == before


def test_init_again_renews_the_copies(clone):
    """git pull updates the scripts of the clone, not their copies."""
    run(clone, "init.sh", "y\n")
    for name in SCRIPTS:
        (clone / name).write_text("old\n")
    run(clone, "init.sh", "y\n")
    for name in SCRIPTS:
        assert (clone / name).read_bytes() == (clone / "BindingInteraction" / name).read_bytes()


def test_clean_puts_back_the_scripts_that_an_older_init_moved(clone):
    before = contents(clone)
    for name in SCRIPTS:
        (clone / "BindingInteraction" / name).rename(clone / name)
    run(clone, "clean.sh")
    assert contents(clone) == before


def test_an_installation_elsewhere_has_the_python_that_stage_1_runs(clone, tmp_path):
    for name in ("README.md", "BindingInteraction/structure.py"):
        shutil.copy2(ROOT / name, clone / name)
    for name in ("source", "misc"):
        (clone / name).mkdir()
    run(clone, "init.sh", f"n\n{tmp_path / 'elsewhere'}\n")
    assert (tmp_path / "elsewhere" / "MHCBI" / "BindingInteraction" / "structure.py").is_file()
