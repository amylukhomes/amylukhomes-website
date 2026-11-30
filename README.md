# Amy Luk Homes — website

Static site (plain HTML/CSS/JS, no framework). The deployable site is the `site/` folder.

## Editing
- Contact info, DRE #, reviews, service areas, sold properties: edit the top of `build.py`
- Page copy: `src/pages/*.html`
- Styles: `site/styles.css` · Interactions: `site/main.js`

Then rebuild: `python3 build.py`

Preview locally: `python3 -m http.server 8765 --directory site` → http://localhost:8765

## Forms
Set `SITE["form_endpoint"]` in `build.py` to a form service URL (e.g. Formspree) to receive
submissions directly. Left blank, forms open a pre-filled email to Amy.

## Properties
Add or update homes in `PROPERTIES` in `build.py`; they appear on the Properties page (active listings and sold homes).

## Deploying
Pushing to `main` auto-deploys `site/` to GitHub Pages via `.github/workflows/pages.yml`.
The workflow runs `python3 build.py` itself, so edits to `build.py` or `src/pages/` (including ones made in GitHub's web editor) go live on their own.
