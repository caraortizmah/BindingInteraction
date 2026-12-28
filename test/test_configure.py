"""Checks on what `mhcbi configure` writes into a project directory.

The pipeline's own code is copied into each project, because the shell scripts run from
there and expect their neighbours beside them. `misc/` is different: it holds the DFTB3
3OB parameter set, 76.7 MB in 226 files, which is read only by the FMO stage in GAMESS.
A project configured without GAMESS never reads it, so it is not copied.
"""

import json
from pathlib import Path

import pytest

from BindingInteraction import __version__, mhcbi

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent

REQUIRED = ("mopac", "propka", "vmd", "babel", "chimera")


def executable(directory: Path, name: str) -> Path:
    """A file that exists and can be run, standing in for an external program."""
    path = directory / name
    path.write_text("#!/bin/sh\nexit 0\n")
    path.chmod(0o755)
    return path


@pytest.fixture(autouse=True)
def home(tmp_path, monkeypatch):
    """A home directory of its own, so no test reads or writes the real configuration."""
    path = tmp_path / "home"
    path.mkdir()
    monkeypatch.setenv("HOME", str(path))
    monkeypatch.delenv("MHCBI_RESULTS", raising=False)
    return path


@pytest.fixture
def repository(tmp_path, monkeypatch):
    """A small stand-in for the clone, so a test never copies the real parameter set."""
    root = tmp_path / "clone"
    (root / "source").mkdir(parents=True)
    (root / "source" / "part1.sh").write_text("#!/bin/bash\n")
    # configure copies organizer.sh to the project root and runs it. The stand-in does only
    # what matters here: like the real one, it puts the example list in mutations/.
    (root / "source" / "organizer.sh").write_text("#!/bin/bash\ncp source/listm.log mutations/\n")
    (root / "source" / "listm.log").write_text("example\n")
    (root / "misc" / "param_DFTB3" / "3ob-3-1").mkdir(parents=True)
    (root / "misc" / "param_DFTB3" / "3ob-3-1" / "C-C.skf").write_text("parameters\n")
    monkeypatch.setattr(mhcbi, "repository_root", lambda: root)
    return root


@pytest.fixture
def programs(tmp_path):
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    return {name: str(executable(bin_dir, name)) for name in REQUIRED}


def configure(tmp_path, programs, gamess=None, name="project", results=None, update=False):
    structure = tmp_path / "molecule.pdb"
    structure.write_text("ATOM      1  N   ALA A   1      0.000   0.000   0.000\n")
    arguments = [
        "configure", "--batch",
        "--pdb", str(structure),
        "--name", name,
    ]
    for program, path in programs.items():
        arguments += [f"--{program}", path]
    if gamess:
        arguments += ["--gamess", gamess]
    if results:
        arguments += ["--results", str(results)]
    if update:
        arguments += ["--update"]
    assert mhcbi.main(arguments) == 0
    return (results or tmp_path / "home" / "mhcbi-results") / name


def test_the_pipeline_scripts_are_copied_into_the_project(tmp_path, repository, programs):
    project = configure(tmp_path, programs)
    assert (project / "source" / "part1.sh").is_file()


def test_the_dftb3_parameters_are_not_copied_without_gamess(tmp_path, repository, programs):
    """The parameter set is 76.7 MB and only the FMO stage in GAMESS reads it. A project
    configured without GAMESS must not carry it."""
    project = configure(tmp_path, programs)
    assert not (project / "misc").exists(), "misc/ was copied although GAMESS is not configured"


def test_the_dftb3_parameters_are_copied_with_gamess(tmp_path, repository, programs):
    gamess = executable(tmp_path / "bin", "gamess")
    project = configure(tmp_path, programs, gamess=str(gamess))
    assert (project / "misc" / "param_DFTB3" / "3ob-3-1" / "C-C.skf").is_file()


def on_path(tmp_path, monkeypatch, *names):
    """A PATH that holds only stand-ins with these names, and no recorded project."""
    bin_dir = tmp_path / "path"
    bin_dir.mkdir()
    for name in names:
        executable(bin_dir, name)
    monkeypatch.setenv("PATH", str(bin_dir))
    monkeypatch.chdir(tmp_path)
    return bin_dir


def test_programs_are_found_under_the_names_they_are_installed_with(tmp_path, monkeypatch):
    """PROPKA 3 installs propka3 and Open Babel 3 installs obabel."""
    bin_dir = on_path(tmp_path, monkeypatch, "propka3", "propka", "obabel", "babel")
    assert mhcbi.find_program("propka") == str(bin_dir / "propka3")
    assert mhcbi.find_program("babel") == str(bin_dir / "obabel")


def test_every_program_of_the_image_can_be_found():
    """docker/README.md lists where the image holds each program. The ones that are not on
    PATH there have to be looked for by their full path."""
    table = (ROOT / "docker" / "README.md").read_text()
    for path in ("/opt/mopac/bin/mopac", "/opt/chimera/bin/chimera"):
        assert f"`{path}`" in table
        assert any(path in names for names in mhcbi.PROGRAM_NAMES.values())


def test_configure_without_the_pipeline_scripts_says_what_to_do(tmp_path, monkeypatch, programs, home):
    """A plain pip install has no source/ beside it. Nothing is created in that case."""
    monkeypatch.setattr(mhcbi, "repository_root", lambda: tmp_path / "site-packages")
    with pytest.raises(SystemExit, match="pip install -e"):
        configure(tmp_path, programs)
    assert not (home / "mhcbi-results").exists()


def recorded(home):
    return json.loads((home / ".config" / "mhcbi.json").read_text())


def test_a_second_project_needs_no_program_path(tmp_path, repository, programs, monkeypatch):
    """The configuration belongs to the user, not to the project (ADR 0013)."""
    first = configure(tmp_path, programs)
    monkeypatch.setattr(mhcbi, "PROGRAM_NAMES", {key: () for key in mhcbi.PROGRAM_ORDER})
    second = configure(tmp_path, {}, name="second")
    assert (second / "pro_paths.out").read_text() == (first / "pro_paths.out").read_text()
    assert not (first / "mhcbi.json").exists()


def test_a_path_given_again_replaces_the_recorded_one(tmp_path, repository, programs, home):
    configure(tmp_path, programs)
    other = str(executable(tmp_path / "bin", "mopac-new"))
    configure(tmp_path, {"mopac": other}, name="second")
    assert recorded(home)["programs"] == {**programs, "mopac": other, "gamess": "no-gamess"}


def test_a_project_is_created_in_the_results_directory(tmp_path, repository, programs, home):
    """Nothing has to be moved after a run (ADR 0013)."""
    assert (configure(tmp_path, programs) / "paths.out").is_file()
    assert recorded(home)["results"] == "~/mhcbi-results"
    elsewhere = tmp_path / "elsewhere"
    project = configure(tmp_path, programs, results=elsewhere)
    assert f"4 :{elsewhere}\n5 :project\n" in (project / "paths.out").read_text()
    configure(tmp_path, programs, name="second")
    assert (elsewhere / "second" / "paths.out").is_file(), "the recorded directory was not used"


def test_the_container_states_the_results_directory(tmp_path, repository, programs, home, monkeypatch):
    """docker run gives it in MHCBI_RESULTS. It is used and not recorded, so the file does not
    show the user name and a container with other directories needs no change."""
    configure(tmp_path, programs)
    mounted = tmp_path / "any name"
    monkeypatch.setenv("MHCBI_RESULTS", str(mounted))
    configure(tmp_path, programs)
    assert (mounted / "project" / "paths.out").is_file()
    assert recorded(home)["results"] == "~/mhcbi-results"
    given = tmp_path / "given"
    configure(tmp_path, programs, results=given)
    assert (given / "project" / "paths.out").is_file(), "--results did not come first"


def test_an_existing_project_is_not_touched(tmp_path, repository, programs):
    """Results of another run may be there."""
    project = configure(tmp_path, programs)
    (project / "source" / "part1.sh").write_text("old\n")
    with pytest.raises(SystemExit, match="already exists"):
        configure(tmp_path, programs)
    assert (project / "source" / "part1.sh").read_text() == "old\n"


def test_update_renews_the_scripts_and_keeps_the_substitution_list(tmp_path, repository, programs):
    """organizer.sh writes the example list over the one of the user."""
    project = configure(tmp_path, programs)
    assert (project / "mutations" / "listm.log").read_text() == "example\n"
    (project / "mutations" / "listm.log").write_text("mine\n")
    (project / "source" / "part1.sh").write_text("old\n")
    configure(tmp_path, programs, update=True)
    assert (project / "mutations" / "listm.log").read_text() == "mine\n"
    assert (project / "source" / "part1.sh").read_text() == "#!/bin/bash\n"


def test_the_results_directory_may_not_be_inside_the_clone(tmp_path, repository, programs, home):
    with pytest.raises(SystemExit, match="results directory is inside the repository"):
        configure(tmp_path, programs, results=repository / "results")
    assert not (repository / "results").exists()
    assert not (home / ".config" / "mhcbi.json").exists()


def test_check_reads_the_configuration_of_the_user(tmp_path, repository, programs, monkeypatch, capsys):
    configure(tmp_path, programs)
    monkeypatch.setattr(mhcbi, "PROGRAM_NAMES", {key: () for key in mhcbi.PROGRAM_ORDER})
    assert mhcbi.main(["check"]) == 0
    assert programs["mopac"] in capsys.readouterr().out


def test_the_configuration_does_not_show_the_home_directory(tmp_path, repository, home):
    """A path under the home directory shows the user name. It is written with ~, and the
    next project still finds the program."""
    inside = {name: str(executable(home, name)) for name in REQUIRED}
    configure(tmp_path, inside)
    assert str(home) not in (home / ".config" / "mhcbi.json").read_text()
    project = configure(tmp_path, {}, name="second")
    assert f"1 :{inside['mopac']}\n" in (project / "pro_paths.out").read_text()


def test_configure_ends_with_the_commands_that_run_the_project(tmp_path, repository, programs, capsys):
    configure(tmp_path, programs)
    printed = capsys.readouterr().out
    assert "cd ~/mhcbi-results/project\n" in printed
    for script in ("run_mhcbi.sh", "run.sh"):
        assert f"bash source/{script} " in printed
        assert (ROOT / "source" / script).is_file()


def test_the_command_reports_its_version(capsys):
    """`mhcbi --version` answers from the one place the version is written."""
    with pytest.raises(SystemExit) as stop:
        mhcbi.main(["--version"])
    assert stop.value.code == 0
    assert capsys.readouterr().out.strip() == f"mhcbi {__version__}"
