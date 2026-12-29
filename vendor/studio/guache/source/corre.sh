#!/bin/bash
# paints: corre.sh <geo> <passes> <out> <set> <size> <drawings> [flags]
cd "$(dirname "$0")/.."; mkdir -p "$3"; exec venv/bin/python src/pinta.py "geo/$1-$5.npz" "$2" "$3" "$4" "$5" "$6" $7 $8 >> "$3/log" 2>&1
