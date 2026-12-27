# The MHCBI BindingInteraction

This folder contains the main scripts. These are the managers for all scripts in the `source` folder. These scripts initialize, configure, test and run the `MHCBI` pipeline.

## Notepadding

First, ensure that you have read all documentation available in the `docs` folder prior to reading this specific information.

The folder is also the Python package `BindingInteraction`: `mhcbi.py` is the command `mhcbi`, `structure.py` reads and writes the coordinate formats, and `validate.py` checks the structures of a run.

## Advanced options

`./init.sh` copies the scripts to the root of the clone. Edit them here, never the copies. `./clean.sh`, in the root, removes the copies and the recorded program paths.

[`docs/developers.md`](../docs/developers.md) explains how to check a change before making a pull request.

You can make a pull request if you consider that your source code changes are important and might improve the pipeline.
