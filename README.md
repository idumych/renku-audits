# Renku OS kit audits

Quality audits of kits in [RenkuOS/Source](https://github.com/RenkuOS/Source) (Package Kit and pkgman, Locale Kit, Storage Kit), and the pull requests that fix what they found.

Site: https://idumych.github.io/pkgman-audit/ (one page per kit: `package.html`, `locale.html`, `storage.html`)

Each kit's data is in its own JSON file (`data.json` for the Package Kit, `locale.json`, `storage.json`); `python3 build.py` builds the pages from them with `template.html` and `overview.html`.
