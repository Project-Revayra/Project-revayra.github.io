# Maintaining the website

The GitHub Pages output is the repository root. Do not change the Pages deployment source without the maintainer's permission. Generated HTML is committed alongside the sources; do not edit generated HTML directly.

## Build and preview

Python 3 is the only dependency. From the repository root:

```sh
python3 tools/build.py
python3 tools/validate.py
python3 -m http.server 8000
```

Open http://localhost:8000/. For an isolated build use `python3 tools/build.py --output /tmp/revayra-site` then `python3 tools/validate.py /tmp/revayra-site`. Inspect the result and `git diff` before committing.

## Content

* Change a device's specifications in `data/devices/<codename>.json` and its compatibility rows in `data/hardware/<codename>.json`. Include the actual test date, build, evidence and limitations; do not infer integration into a default build. Rebuild after editing.
* `content/pages/*.json` holds each page's `path`, `title`, `description` and HTML `body`. The description is used for the meta description and social preview tags, and the validator requires one. A device's `{{specifications}}` and `{{hardware}}` placeholders insert the data. Shared site navigation is in `data/project.json`; shared layout is in `templates/`.
* To add a device, create its specification and hardware JSON files, create a device page source with the placeholders, and add its codename to `device_order` in `data/project.json`. The first three devices also appear on the homepage. Rebuild and validate. Use an existing page as a starting point.
* Add development milestones and news in the appropriate `content/pages/news__*.json` source, and link them from the news index. Record only dates supported by evidence.
* Documentation lives in `content/pages/docs__*.json` or `content/docs/*.md` (headings and paragraphs only). Add a source with a unique public `path`, and add a link from the documentation index. Avoid untested flashing instructions.
* `data/releases/releases.json` controls the published release list. Add an object with `name`, ISO `date`, and `url` for each verified public release. The surrounding release guidance is in `content/pages/downloads.json`. Add real links only once artifacts and corresponding source are actually available. Verify checksums and licensing.
* Add only images with established redistribution rights. Record the source, author and licence with the asset; never label a schematic as a photograph. Preserve the existing logo.

## Review and publication

```sh
git status --short
git diff --check
git diff
# After review:
git add .
git commit -m "Update website"
git push -u origin website-v3
```

Open a pull request from `website-v3` to `main` on GitHub. Obtain maintainer approval before pushing, merging or publishing; confirm the configured GitHub Pages source in repository settings rather than assuming it. Merge only after approval and required checks. Do not publish from this guide without approval.

## Planned alpha

Edit `data/releases/planned.json` to change the alpha target or description everywhere it is shown. It is distinct from the published release list. Rebuild and validate. Never add a link or checksum for an unavailable artifact. The public development source URL and label are maintained in `data/project.json`. Keep its experimental status and corresponding-source limitations accurate.
