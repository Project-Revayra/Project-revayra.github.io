# Project Revayra website

Source and generated static HTML for the official Project Revayra website. Python 3 and its standard library are sufficient to build and validate the site; no permanent backend is required.

```sh
python3 tools/build.py
python3 tools/validate.py
python3 -m http.server 8000
```

Open http://localhost:8000/. The repository root remains the generated GitHub Pages output. See [MAINTAINING.md](MAINTAINING.md) for editing data, review and publication. Device illustrations are schematics, not photographs. No public installable release is currently listed.
