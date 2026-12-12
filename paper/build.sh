#!/bin/sh
# Build the queens-denominators paper: generate and check the figures, then Markdown -> LaTeX -> PDF.
set -e
cd "$(dirname "$0")"
python3 make_figures.py
pandoc queens-denominators.md -s -o queens-denominators.tex
tectonic -X compile queens-denominators.tex
