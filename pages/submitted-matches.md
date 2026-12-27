---
description: What happens to a match after you submit it, from confirmation and disputes to corrections and rating replays, and how OPEN protects ratings from bad results.
---

# How OPEN treats submitted matches

A match from an established, verified Organizer counts as soon as OPEN records it. Other matches wait until players on both teams confirm them. A match can still be disputed, held, or voided later, so read its status again after you submit it.

The [submission format](submission-format.md) has the exact rules for each request.

!!! warning "Demonstration ratings only"

    No OPEN rating is live. The ratings these matches produce today are demonstration ratings. Do not show them to players as OPEN ratings.

## Match statuses

| Status | What it means | Counts toward ratings? |
| --- | --- | --- |
| `pending` | Recorded, and waiting for confirmation. | No |
| `confirmed` | Confirmed by a trusted source or by players on both teams. | Yes, unless `held` is true |
| `disputed` | A player in the match says it is wrong. | No |
| `voided` | Withdrawn, or replaced by a correction. It stays on record. | No |

`held` is separate from the status. It is true while OPEN has an open question about a possible duplicate, and the match does not count until that ends.

Voided is final. A voided match never comes back.

## Who confirms a match

- **A match for a verified Organizer's Event** is confirmed when OPEN records it. The Organizer stands behind the result.
- **A match for an Organizer in its trial period** starts as `pending`. It counts once at least one player on each team confirms it, or an OPEN moderator releases it. Neither the Organizer nor your application can confirm it.
- **A match with no Event** starts as `pending` while your application is in its own trial period, and counts once at least one player on each team confirms it, or an OPEN moderator releases it. After the trial, most are confirmed when OPEN records them. The submission format says [which ones still wait for the players](submission-format.md#after-the-trial-period). Only applications approved to [submit matches directly](submission-format.md#matches-with-no-event) can send one.

Every newly verified Organizer has a trial period, and so does every application newly approved to submit matches directly. It is the same step for everyone and not a penalty.

If nobody confirms a pending match within 30 days of when OPEN recorded it, OPEN voids it. By then it is usually too old to send again: OPEN takes a match only [within 30 days](submission-format.md#how-old-a-match-may-be) of the day it was played.

## Duplicates

The same match can reach OPEN from a player, an Organizer, and a platform. OPEN counts it once.

- **Your own matches.** Your `external_id` says which match it is. Two matches with different IDs are two matches, and both count, even with the same teams, date, and scores. So always retry with the same `external_id`: a new one counts the match twice. The one exception is a disputed match: while it is disputed, no ID tells another match apart from it.
- **Another sender sent the same match.** When an Organizer or another application already sent a match with the same teams, date, and scores, yours is refused with 409 [`duplicate_match`](error-codes.md#409-conflict).
- **Another sender sent other scores.** With the same teams and date but other scores, your match is recorded, and both matches are held: neither counts for now. The hold ends when the people behind both matches vouch for them, when one sender has sent both matches, or when one of the two is voided. After your application's trial, you can [vouch for your match with no Event](submission-format.md#vouching-for-a-held-match). If nobody acts, OPEN can void the newer one.
- **The players reported it too.** A player's report that the other team has not confirmed does not stop your match: yours is recorded beside it and counts. If the other team then confirms a report with the same scores, the two are one match, and only yours counts. If they confirm one with other scores, both are held. While your match would still wait for its players, in the Organizer's trial period or your application's, a report with the same scores makes it a 409 instead.

The submission format has [every case](submission-format.md#two-matches-on-one-day), such as a report the players confirmed before you sent the match.

## Disputes

Any player in a match can dispute it while it is pending or confirmed. It stops counting at once. A dispute ends in one of these ways:

- The player withdraws it.
- For an established Organizer's Event, the Organizer settles it, unless the match was recorded during its trial period. Your application can also correct or void a match it submitted, and must give a [reason](submission-format.md#reasons).
- For a match with no Event, after your application's trial, you can void or correct it with a reason. You can never confirm it yourself.
- Nobody settles it within 30 days, and OPEN voids the match.

For an Organizer in its trial period, for a match recorded during it, and for a match with no Event while your application is in its trial, only the players can settle a dispute. Your correction or void gets 409 [`conflict`](error-codes.md#409-conflict).

OPEN's moderators do not rule on single disputes. The people closest to the match do.

## Corrections and voids

OPEN never edits or deletes a match.

- **A correction** voids the old match and records a new one with its own OPEN Code. When your application made the correction, the old match's `correction` field names the new one.
- **A void** keeps the match on record, and it no longer counts.

You can correct or void only matches your application submitted, and only while it may still [act for that match](submission-format.md#who-may-change-a-match). During your application's trial, you cannot correct or void a match with no Event.

## What happens to ratings

A confirmed match updates its players' ratings soon after it is recorded. When a match that counted is corrected, voided, disputed, or held, OPEN calculates the ratings again from the full record of matches that count. This is a replay.

So a rating can change when the player has not played. Read ratings again from time to time instead of keeping a copy for good. `provisional: true` marks a rating that a replay has not confirmed yet.

## How OPEN protects ratings

| What OPEN does | What it protects against |
| --- | --- |
| Duplicate detection | One match moving ratings twice |
| Score confirmation and disputes | Results that players in the match do not agree with |
| Organizer verification, then a trial period | Invented events and results |
| Review of unusual submissions | A compromised or careless account sending wrong results |
| Moderators who can void a submitter's matches | Damage from a submitter that lost OPEN's trust |

OPEN does not publish how these checks are tuned, because that would help someone get around them. A submission that gets unusual attention is not a judgment about you, and an honest integration does not need to plan for it.

If you find a way around one of these checks, [report it privately](security.md#report-a-vulnerability).
