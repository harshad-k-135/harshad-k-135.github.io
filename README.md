# Harshad Karle — personal website

A source-driven static engineering notebook. HTML templates, JSON and Markdown are rendered by Python 3 and Pandoc 3.8 or newer; `_site/` is disposable generated output.

## Build and preview

```sh
python scripts/build.py
python -m http.server 3456 --directory _site
```

Visit http://localhost:3456/. Unix users can run `bash scripts/build.sh`. The build checks local links. To include PDFs locally, compile the LaTeX files in `cv/` with `pdflatex`, saving them as `cv/cv.pdf` and `cv/resume.pdf`, then rebuild. CI does this automatically. Absent PDFs are not linked.

Edit `data/*.json`, `projects/`, `blog/`, templates and `_partials/`; never edit `_site/`. See BLOGGING.md for publishing. Geist is by the Geist Project Authors under SIL OFL 1.1 (see `assets/fonts/OFL.txt`). The portrait comes from Harshad's existing public portfolio.

## Deploy

Set the repository Pages source to GitHub Actions. After reviewing, push to main. The workflow compiles PDFs, builds, validates and deploys the Pages artifact. It can also be run manually.
