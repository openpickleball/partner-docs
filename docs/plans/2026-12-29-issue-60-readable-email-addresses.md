# Plan: Make email addresses readable without JavaScript (issue #60)

Risk tier: Medium. It is a small additive build step with no forced-High area, raised one tier because only a live deploy can show that the edge honors the comments.

Domain skills: none applies. Django, Ninja, Celery, allauth, React, Expo, FastAPI, Brevo and frontend design cover stacks or visual work this change does not touch.

## Background

`partner.openpb.org` is a DNS-only CNAME to the `open-sites` app on DigitalOcean App Platform (`dig partner.openpb.org CNAME`, and the backend README, "Sites app"). The Cloudflare edge that rewrites the addresses is therefore DigitalOcean's. The dashboard setting the issue prefers, in the openpb.org zone, would not reach this traffic.

Two fixes can work:

- In this repository: wrap each address in `<!--email_off-->` and `<!--/email_off-->`, which Cloudflare documents as the way to exempt an address. This plan does that.
- In the backend's `.do/sites.yaml`: `disable_email_obfuscation: true`, a documented App Platform setting. It covers all the sites in the app, but it is in another repository and Brad must apply the spec. Report it on #60 as an option. Do not change the backend here.

## Acceptance criteria

1. In every HTML page the build writes, each email address in the page's text is inside an `email_off` pair, code blocks included.
2. A link whose `href` is a `mailto:` address, or whose text holds an address, is wrapped whole, because a comment cannot go inside a tag. This holds when Markdown wrote the address as character references.
3. The build finds the addresses itself. A new address on any page needs no markup, so #52 needs no extra step.
4. Nothing changes except the added comments. Scripts, `<head>`, tag attributes, `llms.txt`, `llms-full.txt`, `search.json` and the published OpenAPI files hold no added comment.
5. `CONTRIBUTING.md` describes the build step.
6. After the next deploy, `curl -s https://partner.openpb.org/support/` shows the real address. This cannot be checked before a deploy. The PR says so, and uses "Refs #60", not "Closes #60", so the issue stays open until the check passes.

## Files that change

- `builder/emails.py` (new, SPDX line): `keep_readable(html: str) -> str` and `keep_site_readable(site: Path) -> None`.
- `builder/__main__.py`: call `emails.keep_site_readable(SITE)` right after the Zensical run, and name the step in the module docstring.
- `tests/test_emails.py` (new, SPDX line): unit tests.
- `tests/test_build.py`: one test on the real built site.
- `CONTRIBUTING.md`: "How the build works", a new step after step 5, renumbering the last one.

## Order of work

1. Write the failing build test, commit it red, and freeze it.
2. `keep_readable`: one `re.sub` with an alternation, tried in this order at each position:
   - an HTML comment: returned as is;
   - a whole `head`, `script`, `style`, `noscript`, `textarea` or `xmp` element: returned as is;
   - a whole `<a ...>...</a>` element: wrapped when its unescaped `href` starts with `mailto:` or `html.unescape` of it matches the address pattern, else returned as is. Its tags allow `>` and `</a>` inside quoted attribute values;
   - any other tag, allowing `>` inside quoted attribute values: returned as is;
   - an address in text: wrapped.
   Address pattern: `[\w.%+-]+@[\w-]+(?:\.[\w-]+)+`. It is loose on purpose. A match that is not an address, such as `package@1.2.3`, gets a harmless comment, and the edge can rewrite those too.
   For an address in text, a lookbehind stops the match from starting inside a run of address characters, so a long run is read once and not once per character.
3. `keep_site_readable`: for each `*.html` under the site, read UTF-8, and write only when the text changed.
4. Wire it into the build. Update `CONTRIBUTING.md`.

## Risks

- The edge might ignore the comments. The docs say it honors them. Only the deploy proves it. Fallback: the App Platform setting above.
- Pages reach 1.1 MB. The pattern must not backtrack badly. The build time before and after goes in the PR.
- Riskiest step: the tag pattern. A wrong match would put a comment inside a tag. The build test removes the added comments and compares the text of each page.
- Not chosen: one pair around the whole `<body>`. Cloudflare documents the pair around an address only.
- Not chosen: comments in the Markdown. Each new address would need them, and they cannot go in code blocks.

## Proof

- Criteria 1 and 3: `tests/test_build.py` builds the site, walks each page with `html.parser`, and fails on an address in text outside a pair. It also asserts that the support page and the integration guide's code block hold a wrapped address, so it cannot pass on an empty set.
- Criterion 2: unit tests for a `mailto:` link, an address as link text, and a link written as character references.
- Criterion 4: unit tests that input with addresses only in attributes, a script, the head or a comment comes back unchanged, and that removing the pairs gives back the input. The build test checks that the text files hold no `email_off`.
- Live drive: serve `site/` with `python -m http.server`, `curl` support, security and the three guides, and see the wrapped addresses. In a browser, see that the addresses and the integration guide's code block look the same, and that the copy button copies no comment.

Measured on `origin/main` at 5f7c551, 2026-12-29: `uv run python -m builder`, then `grep -rl email_off site`, finds 0 files. The site holds 9 addresses on 5 pages: support 1, security 4, integration 1 (in a highlighted code block), quick start 1, sandbox 2. The live site hides the address in each place checked on those pages, the code block included.
