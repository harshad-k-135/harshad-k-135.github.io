# Harshad Karle — personal website

A source-driven static engineering notebook. HTML templates, JSON and Markdown are rendered by Python 3 and Pandoc 3.8 or newer; `_site/` is disposable generated output.

## Build and preview

```sh
python scripts/build.py
python -m http.server 3456 --directory _site
```

Visit http://localhost:3456/. Unix users can run `bash scripts/build.sh`. The build checks local links. To include PDFs locally, install `pdflatex` or Tectonic, run `python scripts/build_cv.py`, then rebuild. If the engine is not on PATH, pass `--engine PATH`. CI compiles the documents automatically. Absent PDFs are not linked.

Edit `data/*.json`, `projects/`, `blog/`, templates and `_partials/`; never edit `_site/`. See BLOGGING.md for publishing. Geist is by the Geist Project Authors under SIL OFL 1.1 (see `assets/fonts/OFL.txt`). The portrait comes from Harshad's existing public portfolio.

The lab contains measured SPARK throughput and nine explicitly illustrative models: prefill/decode, KV cache, memory hierarchy, matrix multiplication, tiling, convolution, quantization, Fourier waves and agent orchestration. These models are educational and do not represent benchmark results. The SPARK experiment record links to upstream raw trials and documents the measurement conditions.

## Deploy

Set the repository Pages source to GitHub Actions. After reviewing, push to main. The workflow compiles PDFs, builds, validates and deploys the Pages artifact. It can also be run manually.
