---
description: What happens to a match after you submit it, from confirmation and disputes to corrections and rating replays, and how OPEN protects ratings from bad results.
---

# How OPEN treats submitted matches

A match from an established, verified Organizer counts as soon as OPEN records it. Other matches wait until players on both teams confirm them. A match can still be disputed, held, or voided later, so read its status again after you submit it.

The [submission format](submission-format.md) has the exact rules for each request.

!!! warning "Pilot ratings only"

    No official OPEN rating is live. Pilot ratings are unofficial and can change. Confirmed matches sent during the pilot carry over and count toward official ratings. Sandbox matches never do. The ratings these matches produce today are pilot ratings. Read [what the pilot means](index.md#the-pilot) and [what you may show players](index.md#what-you-may-show-players).

## Match statuses

| Status | What it means | Counts toward ratings? |
| --- | --- | --- |
| `pending` | Recorded, and waiting for confirmation. | No |
| `confirmed` | Confirmed by a trusted source or by players on both teams. | Yes, unless `held` is true |
| `disputed` | A player in the match says it is wrong. | No |
| `voided` | Withdrawn, or replaced by a correction. It stays on record. | No |

`held` is separate from the status. It is true while OPEN has an open question about a possible duplicate, and the match does not count until that ends.

Voided is final. A voided match never comes back.

The drawing shows the usual path of a match for an Organizer's Event. An established Organizer's match is confirmed when OPEN records it. A newly verified Organizer's match waits for the players first, and OPEN voids it if it is not confirmed within 30 days. Later, a match that counts can stop counting, or a correction can take its place.

For a match recorded while its Organizer was newly verified, your application's correction waits for the players, even if they had confirmed the match. The Organizer cannot correct such a match in the OPEN app, and while it is disputed, neither can you. [Who confirms a match](#who-confirms-a-match), [Disputes](#disputes), [Corrections and voids](#corrections-and-voids), and [What happens to ratings](#what-happens-to-ratings) say more.

![How a match becomes a rating. OPEN records the match. It is confirmed at once, or it waits as pending until a player on each team confirms it or a moderator releases it. A confirmed match counts, unless it is held, and OPEN updates the ratings.](images/match-to-rating.svg){ width="440" height="1149" }

## Who confirms a match

- **A match for a verified Organizer's Event** is confirmed when OPEN records it. The Organizer stands behind the result.
- **A match for an Organizer in its trial period** starts as `pending`. It counts once at least one player on each team confirms it, or an OPEN moderator releases it. Neither the Organizer nor your application can confirm it.
- **A match with no Event** starts as `pending` while your application is in its own trial period, and counts once at least one player on each team confirms it, or an OPEN moderator releases it. After the trial, most are confirmed when OPEN records them. The submission format says [which ones still wait for the players](submission-format.md#after-the-trial-period). Only applications approved to [submit matches directly](submission-format.md#matches-with-no-event) can send one.

Every newly verified Organizer has a trial period, and so does every application newly approved to submit matches directly. It is the same step for everyone and not a penalty.

If nobody confirms a pending match within 30 days of when OPEN recorded it, OPEN voids it. By then it is usually too old to send again: OPEN takes a match only [within 30 days](submission-format.md#how-old-a-match-may-be) of the day it was played.

## Duplicates

The same match can reach OPEN from a player, an Organizer, and a platform. OPEN counts it once.

- **Your own matches.** Give each match one `external_id`, and use it for every retry. Two IDs are two matches, and both normally count, even with the same teams, date, and scores. So a retry with a new ID counts the match twice.
- **Another sender sent the same match.** When an Organizer or another application already sent a match with the same teams, date, and scores, yours is normally refused with 409 [`duplicate_match`](error-codes.md#409-conflict).
- **Another sender sent other scores.** With the same teams and date but other scores, your match is normally recorded, and both matches are held: neither counts for now. The people behind each match can vouch for it. After your application's trial, you can [vouch for your match with no Event](submission-format.md#vouching-for-a-held-match). If nobody acts, OPEN can void the newer one.
- **The players reported it too.** After the trial period, a player's report that the other team has not confirmed normally does not stop your match: yours is recorded beside it and counts, and the report does not count as well.

Read `status` and `held` in the answer to a single submission, and list your matches after a bulk request, to see whether each one counts now. The full rules are in the submission format: [two matches on one day](submission-format.md#two-matches-on-one-day) and [after the trial period](submission-format.md#after-the-trial-period).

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
