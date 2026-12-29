# openpickleball/partner-docs

The partner docs site for OPEN, the Open Pickleball Evaluation Network, served at [partner.openpb.org](https://partner.openpb.org). It explains how a platform, club system, or tournament tool integrates with OPEN, and publishes the API reference for each backend release.

> **Project status:** OPEN is in early development. No official OPEN rating is live. Pilot ratings are unofficial and can change. Confirmed matches sent during the pilot carry over and count toward official ratings. Sandbox matches never do.

## Build

With [uv](https://docs.astral.sh/uv/) installed:

```bash
uv sync --locked
uv run python -m builder
```

The site is then in `site/`. Preview it with `python -m http.server -d site`. See [CONTRIBUTING.md](CONTRIBUTING.md) for how the build works and how to add a page or an API release.

## Examples

- [`collection/`](collection/): the partner API requests as a Bruno collection, for the local sandbox.
- [`examples/league-python/`](examples/league-python/): a small Python program for a made-up league that submits matches to the local sandbox and reads ratings, following the integration guide's rules.
- [`skills/`](skills/): agent skills that teach an AI coding assistant the guides' steps and rules: [match submission](skills/open-match-submission/), [ratings and rating cards](skills/open-ratings-and-cards/), and [account linking and webhooks](skills/open-linking-and-webhooks/).

## Security

Please report security problems privately, as the [security policy](https://github.com/openpickleball/.github/blob/main/SECURITY.md) describes.

## License

The site's text is licensed under CC BY 4.0, in `LICENSE`. The build code, workflows, and configuration, the published OpenAPI reference, the submission format page (`pages/submission-format.md`), the match results CSV page and template (`pages/match-results-csv.md` and `pages/match-results-template.csv`), and the error codes page (`pages/error-codes.md`), all API specifications published outside the guide gate, the request collection (`collection/`), the example league integration (`examples/`), and the agent skills (`skills/`) are licensed under Apache-2.0, in `LICENSE-APACHE`. [CONTRIBUTING.md](CONTRIBUTING.md#licenses) lists which files are which. See [how OPEN is licensed](https://github.com/openpickleball/.github/blob/main/LICENSING.md).
