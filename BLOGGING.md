# Writing and publishing

Run `python scripts/new_post.py "Article title"` to create a draft. Markdown and HackMD-style YAML frontmatter are supported by Pandoc. Use Markdown images with descriptive alt text, captions, fenced code, tables, footnotes, citations and `$...$` or `$$...$$` mathematics. Citeproc accepts Pandoc bibliography metadata; supply a bibliography file and verify paths before publication.

Add reusable interactive markup to the article and its implementation in `assets/js/`; label simulations and estimates clearly. This is a trusted-author build: do not include untrusted HTML or scripts.

Preview a draft by temporarily copying it to `blog/`, setting `draft: false`, building and serving `_site/`. Remove the temporary copy afterward. To publish, move the draft to `blog/`, set `draft: false`, supply a date and description, build, inspect and commit. Drafts are excluded from pages, RSS and sitemap.

For news edit `data/news.json`; for research edit `data/research.json`, including status and evidence links; for projects edit `data/projects.json` and the relevant case study. Update the TeX sources in `cv/`, compile and rebuild. Deployment happens from `main` via GitHub Actions.
