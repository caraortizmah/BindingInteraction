# For developers

How to change the code, check it and try it in the container. To use the pipeline, read the
main [`README`](../README.md) instead.

## Two clones

| Clone | Where | Use |
| --- | --- | --- |
| Main clone | on the host | edit, commit and push |
| `~/repo-check` | in the container | get the changes with `git pull` and run them |

The container has the external programs, so real calculations run only there.
[`docker/README.md`](../docker/README.md) explains how to create and open it.

## 1. Check a change on the host

[`test/README.md`](../test/README.md) explains how to create the Python environment, once.
Then, from the root of the main clone:

    source ~/.venvs/mhcbi/bin/activate
    pytest

The checks take a few seconds and need no external program. Commit and push when they pass.

## 2. Get the change in the container

Wait until any calculation has finished: a project reads its input structure from the folder
where it was at the start. Then:

    cd ~/repo-check
    git status --short
    git pull
    source ~/.venvs/mhcbi/bin/activate
    pytest

`git status --short` should print nothing. If it does, see "When the clone is not clean".

## 3. Run a real calculation

Needed when a script in `source/` changed. The short test takes about 20 minutes:

    cd ~/repo-check
    mhcbi configure --batch --pdb test/1bx2shortened.pdb --name check-name
    cp test/listm_test-tmp $MHCBI_RESULTS/check-name/mutations/listm.log
    cd $MHCBI_RESULTS/check-name
    bash source/run_mhcbi.sh

`check-name` is an example: choose any name that no project has yet.

The `cp` line sets the two substitutions of the test. Without it, the project has the example
list, with ten. The run should end with 19 results passed and 0 failed.

Then compare the structures with the reference set:

    cd ~/repo-check
    python3 -m BindingInteraction.validate \
        --run $MHCBI_RESULTS/check-name/calculations/final_pdbs \
        --input test/1bx2shortened.pdb \
        --mutations test/listm_test-tmp \
        --reference test/si_short

The comparison is on composition, not on energies
([ADR 0011](adr/0011-validation-is-structural-not-numerical.md)).

## `./init.sh` and its copies

`./init.sh` copies eight scripts from `BindingInteraction/` to the root of the clone. Git
ignores the copies, and `git pull` does not renew them: run `./init.sh` again after it.
`./clean.sh` removes them, and also the recorded program paths of `./setup.sh`.

Edit the scripts in `BindingInteraction/`, never the copies in the root.

## When the clone is not clean

For the clone in the container, where nothing is edited. **These commands delete uncommitted
work, so do not use them in the main clone:**

    git restore .
    git clean -n
    git clean -f

`git restore .` undoes the changes in tracked files. `git clean -n` lists the untracked files
that `git clean -f` deletes: read the list first. Ignored files, the Python environment and
the results are kept.
