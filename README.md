# Renku OS kit audits

Quality audits of kits in [RenkuOS/Source](https://github.com/RenkuOS/Source) (Package Kit and pkgman, Locale Kit, Storage Kit, App Kit, Support Kit, network stack), and the pull requests that fix what they found.

Site: https://idumych.github.io/renku-audits/ (one page per kit: `package.html`, `locale.html`, `storage.html`, `app.html`, `support.html`, `network.html`)

Each kit's data is in its own JSON file (`data.json` for the Package Kit, `locale.json`, `storage.json`, `app.json`, `support.json`, `network.json`); `python3 build.py` builds the pages from them with `template.html` and `overview.html`.
