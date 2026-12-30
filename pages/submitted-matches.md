---
description: What happens to a match after you submit it, from confirmation and disputes to corrections and rating replays, and how OPEN protects ratings from bad results.
---

# How OPEN treats submitted matches

A match from an established, verified [Organizer](glossary.md#organizer) counts as soon as OPEN records it. Other matches wait until players on both teams confirm them. A match can still be disputed, [held](glossary.md#held), or [voided](glossary.md#void) later, so read its status again after you submit it.

The [submission format](submission-format.md) has the exact rules for each request.

!!! warning "Pilot ratings only"

    No official OPEN rating is live. Pilot ratings are unofficial and can change. Confirmed matches sent during the pilot carry over and count toward official ratings. Sandbox matches never do. The ratings these matches produce today are pilot ratings. Read [what the pilot means](index.md#the-pilot) and [what you may show players](index.md#what-you-may-show-players).

## Match statuses

| Status | What it means | Counts toward ratings? |
| --- | --- | --- |
| `pending` | Recorded, and waiting for confirmation. | No |
| `confirmed` | Confirmed by a trusted source or by players on both teams. | Yes, unless `held` is true |
| `disputed` | A player in the match says it is wrong. | No |
| `voided` | Cancelled, or replaced by a correction. It stays on record. | No |

`held` is separate from the status. It is true while OPEN has an open question about a possible duplicate, and the match does not count until that ends.

Voided is final. A voided match never comes back.

The drawing shows the usual path of a match for an Organizer's Event. An established Organizer's match is confirmed when OPEN records it. A newly verified Organizer's match waits for the players first, and OPEN voids it if it is not confirmed within 30 days. Later, a match that counts can stop counting, or a correction can take its place.

For a match recorded while its Organizer was newly verified, your application's correction waits for the players, even if they had confirmed the match. The Organizer cannot correct such a match in the OPEN app, and while it is disputed, neither can you. [Who confirms a match](#who-confirms-a-match), [Disputes](#disputes), [Corrections and voids](#corrections-and-voids), and [What happens to ratings](#what-happens-to-ratings) say more.

![How a match becomes a rating. OPEN records the match. It is confirmed at once, or it waits as pending until a player on each team confirms it or a moderator releases it. A confirmed match counts, unless it is held, and OPEN updates the ratings.](images/match-to-rating.svg){ width="440" height="1149" }

## Who confirms a match

- **A match for a verified Organizer's [Event](glossary.md#event)** is confirmed when OPEN records it. The Organizer stands behind the result.
- **A match for an Organizer in its [new organizer review period](glossary.md#review-period)**, which begins when OPEN verifies it, starts as `pending`. It counts once at least one player on each team confirms it, or an OPEN [moderator](glossary.md#moderator) [releases](glossary.md#release-a-match) it. Neither the Organizer nor your application can confirm it.
- **A match with no Event** starts as `pending` while your application is in its own review period, and counts once at least one player on each team confirms it, or an OPEN moderator releases it. After that period, most are confirmed when OPEN records them. The submission format says [which ones still wait for the players](submission-format.md#after-the-trial-period). Only applications approved to [submit matches directly](submission-format.md#matches-with-no-event) can send one.

Every newly verified Organizer has a review period, and so does every application newly approved to submit matches directly. The submission format calls it the trial period. It is the same step for everyone and not a penalty.

When a match that an Organizer or an application sent has to wait for its players, OPEN normally emails each of them a link to it, where they confirm or dispute the score. The match is also in their matches in the OPEN app, marked **Needs your confirmation**, until somebody on their team confirms it.

If nobody confirms a pending match within 30 days of when OPEN recorded it, OPEN voids it. By then it is usually too old to send again: OPEN takes a match only [within 30 days](submission-format.md#how-old-a-match-may-be) of the day it was played.

## Duplicates

The same match can reach OPEN from a player, an Organizer, and a platform. OPEN counts it once.

- **Your own matches.** Give each match one `external_id`, and use it for every retry. Two IDs are two matches, and both normally count, even with the same teams, date, and scores. So a retry with a new ID counts the match twice.
- **Another sender sent the same match.** When an Organizer or another application already sent a match with the same teams, date, and scores, yours is normally refused with 409 [`duplicate_match`](error-codes.md#409-conflict).
- **Another sender sent other scores.** With the same teams and date but other scores, your match is normally recorded, and both matches are held: neither counts for now. The people behind each match can [vouch](glossary.md#vouch) for it. After your application's review period, you can [vouch for your match with no Event](submission-format.md#vouching-for-a-held-match). If nobody acts, OPEN can void the newer one.
- **The players reported it too.** After the review period, a player's report that the other team has not confirmed normally does not stop your match: yours is recorded beside it and counts, and the report does not count as well.

Read `status` and `held` in the answer to a single submission, and list your matches after a bulk request, to see whether each one counts now. The full rules are in the submission format: [two matches on one day](submission-format.md#two-matches-on-one-day) and [after the review period](submission-format.md#after-the-trial-period).

## Disputes

Any player in a match can dispute it while it is pending or confirmed. It stops counting at once. A dispute ends in one of these ways:

- The player [withdraws](glossary.md#withdraw) it.
- For an established Organizer's Event, the Organizer settles it, unless the match was recorded during its review period. Your application can also correct or void a match it submitted, and must give a [reason](submission-format.md#reasons).
- For a match with no Event, after your application's review period, you can void or correct it with a reason. You can never confirm it yourself.
- Nobody settles it within 30 days, and OPEN voids the match.

For an Organizer in its review period, for a match recorded during it, and for a match with no Event while your application is in its review period, only the players can settle a dispute. Your correction or void gets 409 [`conflict`](error-codes.md#409-conflict).

OPEN's moderators do not rule on single disputes. The people closest to the match do.

## Corrections and voids

OPEN never edits or deletes a match.

- **A correction** voids the old match and records a new one with its own [OPEN Code](glossary.md#open-code). When your application made the correction, the old match's `correction` field names the new one.
- **A void** keeps the match on record, and it no longer counts.

You can correct or void only matches your application submitted, and only while it may still [act for that match](submission-format.md#who-may-change-a-match). During your application's review period, you cannot correct or void a match with no Event.

If your app sends matches, we strongly recommend a screen where the person who submitted them can see whether each match counts, correct it, or void it. OPEN checks your application, not the person using it, so your app must decide who may do this.

<!-- guides:start -->
The integration guide says [what the screen needs](guides/integration.md#give-organizers-a-screen-to-manage-their-matches).
<!-- guides:end -->

## What happens to ratings

A confirmed match updates its players' ratings soon after it is recorded. When a match that counted is corrected, voided, disputed, or held, OPEN calculates the ratings again from the full record of matches that count. This is a [replay](glossary.md#replay).

So a rating can change when the player has not played. Read ratings again from time to time instead of keeping a copy for good. `provisional: true` marks a rating that a replay has not confirmed yet.

## How OPEN protects ratings

| What OPEN does | What it protects against |
| --- | --- |
| Duplicate detection | One match moving ratings twice |
| Score confirmation and disputes | Results that players in the match do not agree with |
| Organizer verification, then a review period | Invented events and results |
| Review of unusual submissions | A compromised or careless account sending wrong results |
| Moderators who can void a submitter's matches | Damage from a submitter that lost OPEN's trust |

OPEN does not publish how these checks are tuned, because that would help someone get around them. A submission that gets unusual attention is not a judgment about you, and an honest integration does not need to plan for it.

If you find a way around one of these checks, [report it privately](security.md#report-a-vulnerability).
