# Study site

Static site for this package. `npm ci`, then `npm run build` writes `dist/` (index.html, 404.html, data.json); `npm run check` compares dist/data.json back to claims.json and the validated results; `python3 tools/check_export.py <file>` checks an exported model pair. Design contract: UI-SPEC.md.
