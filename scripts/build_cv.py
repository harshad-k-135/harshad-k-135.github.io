#!/usr/bin/env python3
"""Compile CV sources with pdflatex or tectonic into the ignored cv/ PDFs."""
import argparse
import shutil
import subprocess
import tempfile
from pathlib import Path

root = Path(__file__).resolve().parent.parent
parser = argparse.ArgumentParser()
parser.add_argument('--engine', help='Path to pdflatex or tectonic (auto-detected by default)')
args = parser.parse_args()
engine = args.engine or shutil.which('pdflatex') or shutil.which('tectonic')
if not engine:
    parser.error('Install pdflatex or tectonic, or pass --engine PATH')
is_tectonic = 'tectonic' in Path(engine).name.lower()
with tempfile.TemporaryDirectory(prefix='harshad-cv-') as tmp:
    for source, destination in [('academic-cv.tex','cv.pdf'), ('industry-resume.tex','resume.pdf')]:
        path = root/'cv'/source
        command = ([engine, '--outdir', tmp, str(path)] if is_tectonic else
                   [engine, '-interaction=nonstopmode', '-halt-on-error', '-output-directory='+tmp, str(path)])
        subprocess.run(command, check=True, cwd=root)
        shutil.copyfile(Path(tmp)/(path.stem+'.pdf'), root/'cv'/destination)
        print('Built', destination)
