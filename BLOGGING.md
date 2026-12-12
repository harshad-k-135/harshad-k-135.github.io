# Writing and publishing

Run `python scripts/new_post.py "Article title"` to create a draft. Markdown and HackMD-style YAML frontmatter are supported by Pandoc. Use Markdown images with descriptive alt text, captions, fenced code, tables, footnotes, citations and `$...$` or `$$...$$` mathematics. Citeproc accepts Pandoc bibliography metadata; supply a bibliography file and verify paths before publication.

`blog/drafts/example.md` is an editable example. To see it locally on the Writing page, run `python scripts/build.py --preview-example` before starting the preview server. The normal build omits it from the site, sitemap and RSS.

Add reusable interactive markup to the article and its implementation in `assets/js/`; label simulations and estimates clearly. This is a trusted-author build: do not include untrusted HTML or scripts.

Articles support `title`, `description`, `author`, `date`, `updated`, `tags`, `cover`, `cover_alt`, `draft`, and a `related` list of published slugs. Headings generate a contents list; Pandoc renders mathematical notation, syntax highlighting, footnotes and citations. Supply `bibliography` in frontmatter for citeproc and keep its path relative to the repository root. Interactive lab components use semantic controls and are implemented in `assets/js/lab.js`; reuse their `data-component` markup or add a new independent component. SVG and Canvas work without a build step.

Preview a draft by temporarily copying it to `blog/`, setting `draft: false`, building and serving `_site/`. Remove the temporary copy afterward. To publish, move the draft to `blog/`, set `draft: false`, supply a date and description, build, inspect and commit. Drafts are excluded from pages, RSS and sitemap.

For news edit `data/news.json`; for research edit `data/research.json`, including status and evidence links; for projects edit `data/projects.json` and the relevant case study. Update the TeX sources in `cv/`, compile and rebuild. Deployment happens from `main` via GitHub Actions.
