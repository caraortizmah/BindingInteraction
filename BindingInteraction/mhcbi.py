"""Configuration and project setup for the MHCBI pipeline.

Stands beside init.sh, install.sh, setup.sh, pre-run.sh, conf.sh, paths.sh, pro_paths.sh
and source/get_propaths.sh, which keep working until 3.0.0 (ADR 0013).

Three rules it follows that those scripts did not:

- It never writes inside the repository. A project is created in the results directory the
  user chooses, so nothing is moved after a run. An existing project is changed only with
  --update.
- It is repeatable. Every answer can be given on the command line. The program paths and the
  results directory are recorded once for each user, in ~/.config/mhcbi.json, so the next
  project does not ask for them.
- It expands ~ and $HOME. The shell scripts read paths with `read`, which does not, so a
  user who typed $HOME/mhcbi-work got a directory named literally $HOME.

It does not ask whether the external programs are installed. It tests for them.

paths.out and pro_paths.out are written in the format the pipeline scripts already parse,
unchanged.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import stat
import subprocess
import sys

from . import __version__
from pathlib import Path

VERSION_PROBES = {
    "mopac": (["--version"],),
    "propka": (["--version"],),
    "babel": (["-V"],),
    "vmd": (["-dispdev", "text", "-e", os.devnull],),
    "chimera": (["--version"], ["--nogui", "--silent", "--version"]),
    "gamess": (),
}
VERSION_PATTERN = re.compile(r"\b(\d+\.\d+(?:\.\d+)*)\b")

PROGRAMS = (
    ("mopac", "MOPAC", True),
    ("propka", "PROPKA", True),
    ("vmd", "VMD", True),
    ("gamess", "GAMESS", False),
    ("babel", "Open Babel", True),
    ("chimera", "UCSF Chimera", True),
)
PROGRAM_ORDER = ("mopac", "propka", "vmd", "gamess", "babel", "chimera")
# Where each program is looked for, in order. PROPKA 3 and Open Babel 3 install under names
# of their own. MOPAC and Chimera are not on PATH in the image of docker/.
PROGRAM_NAMES = {
    "mopac": ("mopac", "/opt/mopac/bin/mopac"),
    "propka": ("propka3", "propka"),
    "babel": ("obabel", "babel"),
    "chimera": ("chimera", "/opt/chimera/bin/chimera"),
}
NO_GAMESS = "no-gamess"


def resolve(value: str) -> Path:
    """Expand ~ and environment variables, then make the path absolute."""
    return Path(os.path.expandvars(os.path.expanduser(value.strip()))).absolute()


def shorten(path: str | Path) -> str:
    """Write the home directory as ~, so that the user name is not shown. resolve undoes it."""
    home = Path.home()
    return f"~/{Path(path).relative_to(home)}" if Path(path).is_relative_to(home) else str(path)


def ask(prompt: str, default: str = "") -> str:
    """Ask once. An empty answer takes the default when there is one."""
    suffix = f" [{default}]" if default else ""
    while True:
        answer = input(f"{prompt}{suffix}: ").strip()
        if answer:
            return answer
        if default:
            return default
        print("  An answer is needed.")


def find_program(name: str) -> str:
    """Look for a program, so the user is asked only when it is not found."""
    for candidate in PROGRAM_NAMES.get(name, (name,)):
        found = shutil.which(candidate)
        if found:
            return found
    return ""


def repository_root() -> Path:
    """The clone this module was imported from. Read only."""
    return Path(__file__).resolve().parent.parent


def config_path() -> Path:
    """The configuration file of the user (ADR 0013)."""
    return Path.home() / ".config" / "mhcbi.json"


def read_config() -> dict:
    path = config_path()
    return json.loads(path.read_text()) if path.is_file() else {}


def results_directory(args: argparse.Namespace, saved: dict, repository: Path) -> Path:
    """From the command line, then MHCBI_RESULTS, then the saved answer, then ask."""
    default = str(Path.home() / "mhcbi-results")
    value = args.results or os.environ.get("MHCBI_RESULTS") or saved.get("results")
    if not value:
        value = default if args.batch else ask("Results directory", default)
    path = resolve(value)
    if path == repository or repository in path.parents:
        raise SystemExit(
            f"mhcbi: the results directory is inside the repository: {path}\n"
            "       Choose a directory outside it, so a run cannot delete the clone."
        )
    return path


def write_paths_out(target: Path, values: list[str]) -> None:
    """paths.out, in the format conf.sh writes and organizer.sh parses."""
    body = "\n".join(f"{i} :{v}" for i, v in enumerate(values, start=1))
    target.write_text(
        "***Path List***\n"
        "***Do not change any word in this file***\n"
        f"{body}\n"
        "***\n"
    )


def write_pro_paths_out(target: Path, values: list[str]) -> None:
    """pro_paths.out, in the format conf.sh writes.

    source/get_propaths.sh writes the same file with a stray double quote on the header
    line. The pipeline selects lines by number, so the header is never read, and the clean
    form is used here.
    """
    body = "\n".join(f"{i} :{v}" for i, v in enumerate(values, start=1))
    target.write_text(
        "***Program path List***\n"
        "***Do not change any word in this file***\n"
        f"{body}\n"
        "***\n"
    )


def make_executable(directory: Path) -> None:
    for pattern in ("*.sh", "*.tcl"):
        for path in directory.glob(pattern):
            path.chmod(path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


def collect_programs(args: argparse.Namespace, saved: dict) -> dict[str, str]:
    """Program paths, from the command line, then the saved answers, then PATH, then ask."""
    chosen: dict[str, str] = {}
    for key, label, required in PROGRAMS:
        value = getattr(args, key) or saved.get(key) or find_program(key)
        if not value and not args.batch:
            default = NO_GAMESS if key == "gamess" else ""
            value = ask(f"Absolute path of {label}", default)
        if key == "gamess" and (not value or value == NO_GAMESS):
            chosen[key] = NO_GAMESS
            continue
        if not value:
            raise SystemExit(f"mhcbi: no path for {label}. Give --{key} PATH.")
        path = resolve(value)
        if not path.is_file() or not os.access(path, os.X_OK):
            if required:
                raise SystemExit(f"mhcbi: {label} is not an executable file: {path}")
            print(f"  {label} is not executable at {path}, recording it anyway.")
        chosen[key] = str(path)
    return chosen


def program_version(path: Path, key: str) -> str:
    """Ask a program for its version. Each one answers differently, and some not at all."""
    for probe in VERSION_PROBES.get(key, ()):
        try:
            result = subprocess.run(
                [str(path), *probe],
                text=True, capture_output=True, timeout=30, stdin=subprocess.DEVNULL,
            )
        except (OSError, subprocess.TimeoutExpired):
            continue
        for line in (result.stdout + result.returncode * "" + result.stderr).splitlines():
            if "version" in line.lower() or key in line.lower():
                found = VERSION_PATTERN.search(line)
                if found:
                    return found.group(1)
    return "unknown"


def check(args: argparse.Namespace) -> int:
    """Report each required program as found or missing, with its version."""
    recorded = read_config().get("programs", {})
    if recorded:
        print(f"Using the programs recorded in {shorten(config_path())}\n")

    missing = []
    print(f"{'Program':<14}{'Status':<10}{'Version':<12}Path")
    for key, label, required in PROGRAMS:
        value = getattr(args, key) or recorded.get(key) or find_program(key)
        if key == "gamess" and (not value or value == NO_GAMESS):
            print(f"{label:<14}{'skipped':<10}{'':<12}not used in 2.1.0")
            continue
        if not value:
            print(f"{label:<14}{'MISSING':<10}{'':<12}not found")
            if required:
                missing.append(label)
            continue
        path = resolve(value)
        if not path.is_file() or not os.access(path, os.X_OK):
            print(f"{label:<14}{'MISSING':<10}{'':<12}{path} is not executable")
            if required:
                missing.append(label)
            continue
        print(f"{label:<14}{'found':<10}{program_version(path, key):<12}{path}")

    if missing:
        print(f"\nMissing: {', '.join(missing)}")
        return 1
    print("\nAll required programs are present.")
    return 0


def configure(args: argparse.Namespace) -> int:
    repository = repository_root()
    if not (repository / "source" / "organizer.sh").is_file():
        raise SystemExit(
            "mhcbi: the pipeline scripts are not beside this installation.\n"
            "       Clone the repository and run `pip install -e .` in the clone."
        )

    saved = read_config()
    results = results_directory(args, saved, repository)

    pdb = resolve(args.pdb or (not args.batch and ask("PDB structure file")) or "")
    if not pdb.is_file():
        raise SystemExit(f"mhcbi: no such PDB file: {pdb}")

    name = args.name or (not args.batch and ask("Project name", pdb.stem)) or pdb.stem
    project = results / name
    if project.exists() and not args.update:
        raise SystemExit(
            f"mhcbi: the project already exists: {project}\n"
            "       Give another --name, or --update to renew its scripts and paths."
        )

    programs = collect_programs(args, saved.get("programs", {}))
    # MHCBI_RESULTS is stated by docker run at every start, so it is not recorded.
    if args.results or not os.environ.get("MHCBI_RESULTS"):
        saved["results"] = shorten(results)
    saved["programs"] = {key: shorten(value) for key, value in programs.items()}
    config_path().parent.mkdir(parents=True, exist_ok=True)
    config_path().write_text(json.dumps(saved, indent=2) + "\n")

    for directory in ("optimizations", "mutations", "calculations", "fmo-calculations"):
        (project / directory).mkdir(parents=True, exist_ok=True)

    copied = ["source"]
    # misc/ holds the DFTB3 3OB parameter set, 76.7 MB in 226 files, which only the FMO
    # stage in GAMESS reads. A project configured without GAMESS never opens it, so it is
    # not copied. Configuring GAMESS later copies it, because configure is repeatable.
    if programs.get("gamess", NO_GAMESS) != NO_GAMESS:
        copied.append("misc")
    for directory in copied:
        source = repository / directory
        if source.is_dir():
            shutil.copytree(source, project / directory, dirs_exist_ok=True)
    make_executable(project / "source")

    shutil.copy2(pdb, project / pdb.name)

    write_paths_out(
        project / "paths.out",
        [str(repository), str(pdb.parent), pdb.name, str(results), name],
    )
    write_pro_paths_out(
        project / "pro_paths.out",
        [programs[key] for key in PROGRAM_ORDER],
    )

    # organizer.sh puts the example list in mutations/. The list of the user is kept.
    substitutions = project / "mutations" / "listm.log"
    kept = substitutions.read_bytes() if substitutions.is_file() else None
    shutil.copy2(project / "source" / "organizer.sh", project / "organizer.sh")
    result = subprocess.run(
        ["bash", "organizer.sh"], cwd=project, text=True, capture_output=True
    )
    if result.returncode != 0:
        sys.stderr.write(result.stdout + result.stderr)
        raise SystemExit("mhcbi: organizer.sh failed")
    if kept is not None:
        substitutions.write_bytes(kept)

    print(f"Project ready: {project}")
    print("  paths.out and pro_paths.out written")
    print(f"  configuration recorded in {shorten(config_path())}")
    print("\nNext, write your substitutions in mutations/listm.log. Then run the project:")
    print(f"  cd {shorten(project)}")
    print("  bash source/run_mhcbi.sh    (everything, with no questions)")
    print("  bash source/run.sh          (menu, also step by step)")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="mhcbi", description="Configure an MHCBI project."
    )
    parser.add_argument(
        "--version", action="version", version=f"mhcbi {__version__}",
        help="report the version of the installed package",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    configure_parser = sub.add_parser(
        "configure", help="create or reconfigure a project directory"
    )
    configure_parser.add_argument("--pdb", help="PDB structure file")
    configure_parser.add_argument(
        "--results", help="directory for the projects, outside the repository"
    )
    configure_parser.add_argument("--name", help="project name, default the PDB file stem")
    for key, label, _ in PROGRAMS:
        configure_parser.add_argument(f"--{key}", help=f"absolute path of {label}")
    configure_parser.add_argument(
        "--batch", action="store_true", help="never ask; fail if an answer is missing"
    )
    configure_parser.add_argument(
        "--update", action="store_true",
        help="renew the scripts and paths of an existing project; its results stay",
    )
    configure_parser.set_defaults(func=configure)

    check_parser = sub.add_parser(
        "check", help="report each required program as found or missing, with version"
    )
    for key, label, _ in PROGRAMS:
        check_parser.add_argument(f"--{key}", help=f"absolute path of {label}")
    check_parser.set_defaults(func=check)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
