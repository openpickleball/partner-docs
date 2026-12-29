---
description: Where to ask a question, report a bug or a security problem, and see whether OPEN is working, and what to put in a report.
---

# Support and status

| If you want to | Go to |
| --- | --- |
| Ask a question about integrating with OPEN | [GitHub Discussions](https://github.com/openpickleball/.github/discussions) |
| Report a bug in the API | [Backend issues](https://github.com/openpickleball/backend/issues) |
| Report a mistake or a gap on this site | [Partner docs issues](https://github.com/openpickleball/partner-docs/issues) |
| Get help without a GitHub account | Email `info@openpb.org`. Do not send security reports there. |
| Report a security problem | Privately, to `security@openpb.org`. See [Report a vulnerability](security.md#report-a-vulnerability). |
| See whether OPEN is working | [status.openpb.org](https://status.openpb.org) |
| See how much OPEN is used | The [public network stats](#network-stats) |

Volunteers run OPEN, so a reply may take a few days.

## What to put in a report

- The operation, such as `POST /api/v1/partner/matches`.
- The time of the request, in UTC.
- The HTTP status and the error `code`.
- The value of the `X-Request-ID` header, if the answer has one. It is new for every request, and it lets a maintainer find your request in the logs. Log it on your side.
- What you expected, and what happened.

Discussions and issues are public, and email is not a safe place for a secret. Never post or email:

- a client secret, an access token, or a refresh token
- a real player's name, contact details, OPEN Code, or match history

Use made-up values in an example, such as `P-7K3M-QX9H`. If you posted or emailed a client secret by mistake, deleting the message is not enough: [end the secret](security.md#if-your-client-secret-leaks).

## Check the status from your code

[status.openpb.org](https://status.openpb.org) shows whether the API is up, and any incident or planned maintenance. It runs apart from OPEN, so it stays up when OPEN is down.

`GET /api/v1/status/ratings` says whether ratings are keeping up with confirmed matches. It needs no token. Its `status` is `ok` or `delayed`, and `engine_version` and `spec_version` name the rating engine and the rating specification in use. `GET /api/v1/status/webhooks` and `GET /api/v1/status/email` say the same for webhook events and for OPEN's emails.

## Network stats

[`GET /api/v1/status/network`](https://api.openpb.org/api/v1/status/network) says how much OPEN is used. It needs no token. It counts the matches that count toward ratings, the players with a rating, the organizers and events active in the last 30 days, and the approved partner applications. It also names the last replay of the match record: its date, its config version, and its config fingerprint.

No count is exact. A count under 10 is `null` with `below_threshold: true`: read it as "fewer than 10", which can be zero. Every other count is rounded down to the nearest 10, so 19 is 10. OPEN counts about every 15 minutes.

The stats are not part of the [partner contract](versioning.md#what-the-promise-covers), so they can change with no notice. A script on another website cannot read them in a browser.
