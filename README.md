# openpickleball/partner-docs

The partner docs site for OPEN, the Open Pickleball Evaluation Network, to be served at [partner.openpb.org](https://partner.openpb.org). It explains how a platform, club system, or tournament tool integrates with OPEN, and publishes the API reference for each backend release.

> **Project status:** OPEN is in early development, and no OPEN rating is live. Any rating the API serves is a demonstration rating.

## Build

With [uv](https://docs.astral.sh/uv/) installed:

```bash
uv sync --locked
uv run python -m builder
```

The site is then in `site/`. Preview it with `python -m http.server -d site`. See [CONTRIBUTING.md](CONTRIBUTING.md) for how the build works and how to add a page or an API release.

## Security

Please report security problems privately, as the [security policy](https://github.com/openpickleball/.github/blob/main/SECURITY.md) describes.

## License

Everything in this repository, the site's text, the API specification it publishes, and its code, is licensed under Apache-2.0, in `LICENSE`. See [how OPEN is licensed](https://github.com/openpickleball/.github/blob/main/LICENSING.md).
