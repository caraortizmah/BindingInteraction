"""Checks on the test harness itself, against a fabricated run.

`source/tester.sh` reads its paths from `paths.out` and `pro_paths.out` and then only
inspects files. It calls no external program, so a whole run can be fabricated: empty
files in the shape a real run leaves behind, with MOPAC's banner written into the
outputs. A complete calculation costs hours; this costs a tenth of a second, and it
exercises the shipped script rather than a copy of its logic.

What it pins:

- a complete run reports no failure
- a run reports a failure when a file is missing, so the harness is able to fail
- an output that ended abnormally is counted among the failures and not among the
  passes, which the word NORMALLY inside ABNORMALLY used to prevent
- a job passes only with its archive: MOPAC prints the normal banner also when it
  refuses the geometry, and then writes no .arc
- stage 3 compares three final structures for each substituted one, so a complete run
  is not reported as incomplete
"""

import re
import shutil
import subprocess
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
TESTER = ROOT / "source" / "tester.sh"

NAME = "1bx2shortened"
VARIANTS = ("noW", "P02_2A", "P06_2A")
SUBSTITUTIONS = ("P02", "P06")
NORMAL = "          *  JOB ENDED NORMALLY  *\n"
ABNORMAL = "          *  JOB ENDED ABNORMALLY  *\n"

ANSI = re.compile(r"\x1b\[[0-9;]*m")


def write(path: Path, text: str = "") -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    return path


def job(directory: Path, stem: str, banner: str = NORMAL) -> None:
    """One MOPAC step: its input, its output with a banner, and its archive."""
    write(directory / f"{stem}.mop")
    write(directory / f"{stem}.out", banner)
    write(directory / f"{stem}.arc")


@pytest.fixture
def run(tmp_path):
    """A complete run, in the shape tester.sh walks, with nothing calculated."""
    work = tmp_path / "workdir_test"
    project = work / NAME
    project.mkdir(parents=True)

    write(project / "paths.out", "***Path List***\n"
          f"1 :{ROOT}\n2 :{tmp_path}\n3 :{NAME}.pdb\n4 :{work}\n5 :{NAME}\n***\n")
    write(project / "pro_paths.out", "***Program List***\n"
          "1 :/usr/bin/mopac\n2 :/usr/bin/propka\n3 :/usr/bin/vmd\n"
          "4 :no-gamess\n5 :/usr/bin/obabel\n6 :/usr/bin/chimera\n***\n")

    optimisations = project / "optimizations" / NAME
    for folder in ("original", "dowser"):
        (optimisations / folder).mkdir(parents=True)
    write(optimisations / "2nd_step" / "final_step.pdb")
    write(optimisations / "2nd_step" / "pdbformopac_final_step.pdb")
    write(optimisations / "3rd_step" / "molpdbw.pdb")
    job(optimisations / "3rd_step", "molpdbw_H")
    job(optimisations / "4th_step", "input_OptH")
    job(optimisations / "5th_step", "input_Optall")
    write(optimisations / "6th_step" / "org_coord.pdb")
    write(optimisations / "6th_step" / "org_coord.arc")
    (project / "optimizations" / "output").mkdir(parents=True, exist_ok=True)

    mutations = project / "mutations"
    write(mutations / "listm.log")
    write(mutations / "res_charges.pdb")
    write(mutations / f"chimera_mut_{NAME}.py")
    for tag in SUBSTITUTIONS:
        job(mutations / tag, f"{NAME}-{tag}")
        job(mutations / f"mutation_{tag}", f"{NAME}_{tag}_2A")
    for variant in VARIANTS:
        write(mutations / "tobe_charged" / f"{variant}.pdb")
        write(mutations / "tobe_charged" / f"{variant}.arc")

    calculations = project / "calculations"
    for variant in VARIANTS:
        write(calculations / "tobe_charged" / f"{variant}.arc")
        charged = calculations / f"{variant}_charged"
        job(charged, "new_input")
        for part, stem in (("complex", "comp_final"), ("pep", "pep_final"),
                           ("comp-pep", "comp-pep_final")):
            job(charged / f"{part}_{variant}", f"{stem}_{variant}")
        for kind in "CRL":
            write(calculations / "final_pdbs" / f"{kind}_{variant}.pdb")

    shutil.copy2(TESTER, project / "tester.sh")
    (project / "tester.sh").chmod(0o755)
    return project


def run_tester(project: Path) -> str:
    result = subprocess.run(["bash", "tester.sh"], cwd=project,
                            text=True, capture_output=True)
    return ANSI.sub("", result.stdout)


def verdicts(report: str) -> dict:
    found = {}
    for line in report.splitlines():
        if "..." in line:
            name, _, verdict = line.rpartition("...")
            verdict = verdict.strip()
            if verdict in ("passed", "failed", "incomplete"):
                found[name.strip()] = verdict
    return found


def test_a_complete_run_reports_no_failure(run):
    report = run_tester(run)
    assert "Total results passed ...  19" in report, report
    assert "Total results failed ...  0" in report, report
    wrong = {k: v for k, v in verdicts(report).items() if v != "passed"}
    assert not wrong, f"{wrong}\n\n{report}"


def test_stage_three_counts_three_structures_for_each_substituted_one(run):
    """Nine final files for three substituted structures is complete, not incomplete."""
    report = run_tester(run)
    overall = [k for k in verdicts(report) if k.startswith("Stage 3: Overall substituted")]
    assert overall, report
    assert verdicts(report)[overall[0]] == "passed", report


def test_an_abnormal_ending_is_counted_as_a_failure(run):
    """The word NORMALLY is inside ABNORMALLY. Counting it put failures among passes."""
    output = run / "calculations" / "noW_charged" / "complex_noW" / "comp_final_noW.out"
    output.write_text(ABNORMAL)
    report = run_tester(run)
    assert "Total results passed ...  18" in report, report
    assert "Total results failed ...  1" in report, report


@pytest.mark.parametrize("text", [
    pytest.param(NORMAL, id="ended normally, as with a refused geometry"),
    pytest.param("", id="stopped in the middle"),
])
def test_a_job_without_its_archive_is_a_failure(run, text):
    """MOPAC writes the .arc last, and only for a calculation that it finished."""
    output = run / "calculations" / "noW_charged" / "complex_noW" / "comp_final_noW.out"
    output.write_text(text)
    output.with_suffix(".arc").unlink()
    report = run_tester(run)
    assert "Total results passed ...  18" in report, report
    assert "Total results failed ...  1" in report, report
    assert "comp_final_noW.out: failed" in report, report


def test_the_harness_reports_a_missing_file(run):
    """A harness that cannot fail reports nothing. Removing an archive must show."""
    (run / "optimizations" / NAME / "4th_step" / "input_OptH.arc").unlink()
    report = run_tester(run)
    assert "failed" in report, report
