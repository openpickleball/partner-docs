---
description: What each OAuth scope lets your application do, what every partner operation returns field by field, and what OPEN never shares about a player.
---

# Scopes and data shared

A partner gets a player's OPEN Code, a link to their OPEN profile, their singles and doubles ratings, and the matches its own application submitted. It never gets a player's name, email, or home city. It gets a player's age and gender division only when that player allows it through Log in with OPEN.

This page lists every operation a partner can call and every field it returns, for the backend release [v0.3.0](api/index.md).

!!! warning "Pilot ratings only"

    No official OPEN rating is live. Pilot ratings are unofficial and can change. Confirmed matches sent during the pilot carry over and count toward official ratings. Sandbox matches never do. Every rating the API serves is a pilot rating (`demonstration: true`). Read [what you may show players](index.md#what-you-may-show-players).

## The scopes

| Scope | What it allows |
| --- | --- |
| `ratings:read` | Read the singles and doubles ratings, and the rating history, of any player OPEN shares with partners. Look up their peak ratings. Ask for rating cards for your registered websites. |
| `matches:read` | Read the matches your application submitted, and list the Organizers it acts for and the Clubs that granted it. |
| `matches:write` | Submit matches, check a batch before you submit it, correct and void your own matches, vouch for one held as a possible duplicate, and list the Organizers your application acts for and the Clubs that granted it. |
| `profile:read` | Read the OPEN Code and profile link of a player who linked their account, and record your own ID for that player. It works only with a player's token from Log in with OPEN. |
| `eligibility:read` | Read the OPEN Code, age, and gender division of a player who linked their account, to check which events they can enter. It works only with a player's token from Log in with OPEN. |
| `webhooks:manage` | Set up, change, and delete your application's webhook endpoints, and change their signing secrets. |

### Scope Sets

Each approved application holds one Scope Set. It limits the scopes a client credentials token can ask for.

- `read_only`: `ratings:read` and `webhooks:manage`.
- `results_only`: `matches:write` and `matches:read`. It is for an application that only sends results and reads them back.
- `submitter`: `matches:write`, `matches:read`, `ratings:read`, `profile:read`, `eligibility:read`, and `webhooks:manage`.

An application cannot move between `read_only` and `results_only` directly, since neither holds the other's scopes. Ask for `submitter`. Moderators can narrow it after they approve it.

A `results_only` application gets no webhook events, so it [reads its matches](submission-format.md#endpoints) to see a change. If a moderator narrows your application to that set, it can no longer change or delete its webhook endpoints.

A token request names each scope it needs. There are no default scopes, and a token never gets a scope outside your Scope Set. If a moderator narrows your Scope Set, the lost scopes stop working at once, also for tokens you already hold.

### A player's token

When a player links their account with Log in with OPEN, your application gets a token for that player. It can hold only `profile:read`, `ratings:read`, and `eligibility:read`, whichever Scope Set your application has. It can never submit or change a match.

The player sees each scope you ask for and allows or refuses them together. A token never gains a scope later: to add one, send the player through Log in with OPEN again.

With `ratings:read`, that token reads the ratings of any player OPEN shares with partners, as your own token does. It opens no extra data about the player who linked. Only `eligibility:read` does that: it adds their age and gender division. A player's token cannot ask for rating cards: `POST /api/v1/rating-cards` answers it with 403 [`forbidden`](error-codes.md#403-forbidden).

A player who allows `ratings:read` also lets the websites you registered show their rating card. When they remove your application, their card stops showing a rating.

<!-- guides:start -->
The [integration guide](guides/integration.md#2-get-an-access-token) shows how to get a token, and the [account linking guide](guides/account-linking.md) covers Log in with OPEN.
<!-- guides:end -->

## What each operation returns

Every operation here needs an access token. The "Returns" column names the object in a successful answer, and the [next table](#every-field-you-can-get) lists its fields.

| Operation | Scope | What it does | Returns |
| --- | --- | --- | --- |
| `GET /api/v1/partner/players/{code}/ratings` | `ratings:read` | Reads one player's current ratings. | `PlayerRatingsOut` |
| `GET /api/v1/partner/players/{code}/rating-history` | `ratings:read` | Lists the changes to one player's ratings, newest first. | `PagedPartnerRatingHistoryItemOut` |
| `GET /api/v1/partner/ratings` | `ratings:read` | Looks up the ratings of many players, with their peak ratings if you ask. | `PartnerRatingsOut` |
| `POST /api/v1/partner/ratings/lookup` | `ratings:read` | The same lookup, with the players in the body. It only reads. | `PartnerRatingsOut` |
| `POST /api/v1/rating-cards` | `ratings:read` | Makes rating card addresses for many players, for your registered websites. A player's token cannot call it. | `RatingCardsOut` |
| `GET /api/v1/partner/matches` | `matches:read` | Lists the matches your application submitted. | `PagedSubmittedMatchOut` |
| `GET /api/v1/partner/matches/{code}` | `matches:read` | Reads one match your application submitted. | `SubmittedMatchOut` |
| `POST /api/v1/partner/matches` | `matches:write` | Submits one match. | `SubmittedMatchOut` |
| `PATCH /api/v1/partner/matches/{code}` | `matches:write` | Corrects a match: voids it and records a new one. | `SubmittedMatchOut` |
| `DELETE /api/v1/partner/matches/{code}` | `matches:write` | Voids a match. | Nothing |
| `POST /api/v1/partner/matches/bulk` | `matches:write` | Submits many matches. | `PartnerBulkSubmissionOut` |
| `POST /api/v1/partner/matches/bulk/check` | `matches:write` | Checks many matches and records none. | `PartnerBulkCheckOut` |
| `POST /api/v1/partner/matches/{code}/vouch` | `matches:write` | Says that a match held as a possible duplicate is a separate match. | `SubmittedMatchOut` |
| `GET /api/v1/partner/organizers` | `matches:read` or `matches:write` | Lists the Organizers your application acts for. | A list of `PartnerOrganizerOut` |
| `GET /api/v1/partner/clubs` | `matches:read` or `matches:write` | Lists the Clubs that let your application name them on a match with no Event. | `PagedPartnerClubOut` |
| `GET /api/v1/partner/webhooks` | `webhooks:manage` | Lists your webhook endpoints. | `WebhookEndpointOut` |
| `POST /api/v1/partner/webhooks` | `webhooks:manage` | Registers a webhook endpoint and shows its signing secret once. | `WebhookEndpointSecretOut` |
| `GET /api/v1/partner/webhooks/{code}` | `webhooks:manage` | Reads one webhook endpoint. | `WebhookEndpointOut` |
| `PATCH /api/v1/partner/webhooks/{code}` | `webhooks:manage` | Changes an endpoint's URL or events, or turns it on or off. | `WebhookEndpointOut` |
| `DELETE /api/v1/partner/webhooks/{code}` | `webhooks:manage` | Deletes a webhook endpoint. | Nothing |
| `POST /api/v1/partner/webhooks/{code}/rotate-secret` | `webhooks:manage` | Makes a new signing secret and shows it once. | `WebhookEndpointSecretOut` |
| `POST /api/v1/partner/webhooks/{code}/test` | `webhooks:manage` | Sends a made-up event. It works in the sandbox only. | `WebhookTestEventOut` |
| `GET /api/v1/me` | `profile:read` | Reads which player linked their account. | `LinkedPlayerOut` |
| `GET /api/v1/me/eligibility` | `eligibility:read` | Reads the age and gender division of the player who linked their account. | `PlayerEligibilityOut` |
| `PUT /api/v1/me/platform-link` | `profile:read` | Records your own ID for the player who linked. | `PlatformLinkOut` |

### Every field you can get

The [API reference](api/index.md) says what each field means. An error answer has its own body, described on the [error codes](error-codes.md) page.

| Object | Fields |
| --- | --- |
| `PlayerRatingsOut` | `code`, `profile_url`, `demonstration`, `ratings` |
| `RatingOut` | `rating`, `reliability`, `reliability_level`, `reliability_path`, `provisional`, `established`, `official`, `demonstration`, `spec_version`, `updated_at`, `matches_played`, `last_played` |
| `ReliabilityPathOut` | `assumed_match`, `connectivity_capped`, `engine_version`, `matches_needed_new_contacts`, `matches_needed_same_contacts`, `target`, `verified_matches_needed` |
| `AssumedMatchOut` | `best_of`, `effective_weight`, `game_target`, `games_played`, `match_type`, `played_on` |
| `PagedPartnerRatingHistoryItemOut` | `items`, `count` |
| `PartnerRatingHistoryItemOut` | `rating_format`, `kind`, `rating`, `delta`, `reliability`, `reliability_level`, `provisional`, `established`, `official`, `demonstration`, `spec_version`, `recorded_at` |
| `PartnerRatingsOut` | `demonstration`, `results` |
| `PartnerRatingResultOut` | `player`, `platform_player_id`, `found`, `code`, `profile_url`, `ratings`, `peak_ratings` |
| `PartnerPeakRatingsOut` | `demonstration`, `minimum_reliability`, `peaks`, `replay`, `window_days`, `window_start` |
| `PartnerFormatPeaksOut` | `lifetime_high`, `window_peak` |
| `PartnerPeakRatingOut` | `demonstration`, `official`, `rating`, `reliability`, `spec_version` |
| `ReplayProvenanceOut` | `as_of`, `config_fingerprint`, `config_version`, `engine_version`, `params_version`, `spec_version` |
| `RatingCardsOut` | `cards`, `expires_at` |
| `RatingCardOut` | `card`, `player`, `url` |
| `PagedSubmittedMatchOut` | `items`, `count` |
| `SubmittedMatchOut` | `code`, `external_id`, `status`, `held`, `event`, `club`, `played_on`, `location`, `format`, `scoring_type`, `best_of`, `game_target`, `win_by`, `score_cap`, `team_a`, `team_b`, `games`, `event_label`, `bracket_label`, `match_type`, `created_at`, `correction` |
| `PlayerRefOut` | `code`, `platform_player_id` |
| `GameOut` | `number`, `team_a`, `team_b` |
| `PartnerBulkSubmissionOut` | `succeeded`, `failed` |
| `BulkSucceededOut` | `external_id`, `code` |
| `PartnerBulkCheckOut` | `passed`, `failed` |
| `BulkCheckPassedOut` | `external_id` |
| `SubmissionFailureOut` | `external_id`, `code`, `message`, `errors` |
| `FieldError` | `field`, `code`, `message`, `existing_code` |
| `PartnerOrganizerOut` | `organizer`, `relation`, `verified`, `granted_at` |
| `LinkedPlayerOut` | `player`, `profile_url` |
| `PlayerEligibilityOut` | `player`, `age`, `gender_division` |
| `PlatformLinkOut` | `player`, `platform_player_id` |
| `PagedPartnerClubOut` | `items`, `count` |
| `PartnerClubOut` | `club`, `name`, `granted_at` |
| `WebhookEndpointOut` | `code`, `url`, `events`, `active`, `created_at`, `disabled_at`, `disabled_by_open`, `previous_secret_expires_at` |
| `WebhookEndpointSecretOut` | `code`, `url`, `events`, `active`, `created_at`, `disabled_at`, `disabled_by_open`, `previous_secret_expires_at`, `secret` |
| `WebhookTestEventOut` | `id`, `type`, `created_at` |

A webhook event is not an answer to a request, so it is not in this table. The [webhook documentation](https://github.com/openpickleball/backend/blob/v0.3.0/docs/partners/webhooks.md#events) lists what each event holds. A rating event comes only for a player with a confirmed link to your application: their own through Log in with OPEN, or one from an Organizer that owns or granted it.

## Age and gender division

OPEN shares these two only through `GET /api/v1/me/eligibility`, and only with the token of a player who allowed `eligibility:read`. Use them to check which events that player can enter.

- The player's consent decides, not their privacy settings in OPEN. Players aged 13 to 17 can allow it too.
- `age` is in whole years. OPEN does not know the day of birth, so it counts a player as born on the last day of their birth month.
- `gender_division` is `mens`, `womens`, or null when it is not known.
- A player who linked your application before you asked for this scope must allow it first.

## What OPEN never shares

No partner operation returns any of these, with any scope:

- a player's name or email
- their birth year and month
- their city or region
- their picture

You accept these sharing rules when you register your application.

OPEN also keeps doubles category stats (mixed, men's, and women's) out of partner answers. A category stat would reveal a player's gender division without their consent. You get `singles` and `doubles` only, the two formats that OPEN's official ratings will use.

## Which players OPEN shares

OPEN shares a player with partners while their account is active and their birth year and month are on file.

Players aged 13 to 17 are shared like adults. A rating is an assessment of skill at a game, and one standard has to work the same way for every player whose matches count. Their stricter privacy settings inside OPEN stay as they are. Those settings decide what other players see. A partner gets the same about a player aged 13 to 17 as about an adult.

OPEN never shares:

- a player whose account is inactive or deleted
- a player whose birth year and month were removed
- a player whose stored birth year and month would make them under 13. OPEN does not allow players under 13, so this is a wrong or false entry that a moderator has not removed yet.

### When a player is not shared

OPEN answers as if the player did not exist, and never says why:

- A rating read gets 404 [`not_found`](error-codes.md#404-not-found), the same as an unknown code.
- A lookup result has `found: false`.
- In a match you submitted, that player's `code` is null.

Do not guess at a reason, and do not show one to your players.
