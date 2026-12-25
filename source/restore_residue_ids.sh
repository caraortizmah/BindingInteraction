#!/bin/bash

#Author: Carlos Andres Ortiz Mahecha
#
#@comment:
#This program restores the chain identifier and the residue number of a file joined by
#Open Babel.
#
#Open Babel 3 rewrites both when it joins molecules (option -j). The chains are relabelled
#sequentially as A, B, C..., so chain P, the peptide, becomes C and the chain of the Dowser
#waters is emptied. The residues of every chain are renumbered from 1, so the peptide of
#1bx2shortened, numbered 7 to 20, becomes 1 to 14.
#
#Both break the stages that follow. They select the peptide by chain P, and the list of
#substitutions names residues by their number in the original structure. Open Babel 2, used
#until 2020, preserved both: see test/mopac2016/. Open Babel offers no option for this.
#
#Open Babel does preserve the atom order, so the identifiers are copied back from the files
#that were given to it, in the same order. Columns 22 to 27 of each coordinate line are
#restored: the chain identifier, the residue number and the insertion code. Everything else,
#the coordinates included, is left as Open Babel wrote it. The atom counts must match; if
#they do not, the file is left untouched and the script fails.

joined="$1"
shift

if [ -z "$joined" ] || [ -z "$1" ]
then
  echo "It lacks one or several arguments to execute this script"
  echo "For instance: ./restore_residue_ids.sh joined.pdb input_1.pdb input_2.pdb"
  exit 1
else
  echo "Executing restore_residue_ids.sh over "$joined
fi

if [ ! -f "$joined" ]
then
  echo "restore_residue_ids.sh: $joined does not exist"
  exit 1
fi

aux_ids=$(mktemp)
aux_out=$(mktemp)

awk '/^ATOM/ || /^HETATM/ {printf "%-6s\n", substr($0,22,6)}' "$@" > "$aux_ids"

let n_in=$(wc -l < "$aux_ids")
let n_out=$(awk '/^ATOM/ || /^HETATM/' "$joined" | wc -l)

if [ "$n_in" -ne "$n_out" ]
then
  echo "restore_residue_ids.sh: atom counts differ, $n_in in the inputs and $n_out in $joined"
  echo "The identifiers were not restored. Check the Open Babel step."
  rm -f "$aux_ids" "$aux_out"
  exit 1
fi

awk -v idfile="$aux_ids" '
     BEGIN{ i=0; while ((getline line < idfile) > 0) { i++; id[i]=line } j=0 }
     /^ATOM/ || /^HETATM/ { j++; printf "%s%s%s\n", substr($0,1,21), id[j], substr($0,28); next }
     { print }' "$joined" > "$aux_out"

mv "$aux_out" "$joined"
rm -f "$aux_ids"

echo "restore_residue_ids.sh: chain identifiers and residue numbers restored in $joined over $n_out atoms"
