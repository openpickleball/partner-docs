---
description: What each OAuth scope lets your application do, what every partner operation returns field by field, and what OPEN never shares about a player.
---

# Scopes and data shared

A partner gets a player's OPEN Code, a link to their OPEN profile, their singles and doubles ratings, and the matches its own application submitted. It never gets a player's name, email, age, gender division, or home city.

This page lists every operation a partner can call and every field it returns, for the backend release [v0.1.3](api/index.md).

!!! warning "Demonstration ratings only"

    No OPEN rating is live. Every rating the API serves is a demonstration rating (`demonstration: true`). Do not show it to players as an OPEN rating.

## The scopes

| Scope | What it allows |
| --- | --- |
| `ratings:read` | Read the singles and doubles ratings, and the rating history, of any player OPEN shares with partners. |
| `matches:read` | Read the matches your application submitted, and list the Organizers it acts for. |
| `matches:write` | Submit matches, check a batch before you submit it, correct and void your own matches, and list the Organizers your application acts for. |
| `profile:read` | Read the OPEN Code and profile link of a player who linked their account, and record your own ID for that player. It works only with a player's token from Log in with OPEN. |
| `webhooks:manage` | Nothing yet. OPEN has no webhooks, and no operation uses this scope. |

### Scope Sets

Each approved application holds one Scope Set. It limits the scopes a client credentials token can ask for.

- `read_only`: `ratings:read` and `webhooks:manage`.
- `submitter`: every scope.

A token request names each scope it needs. There are no default scopes, and a token never gets a scope outside your Scope Set. If a moderator narrows your Scope Set, the lost scopes stop working at once, also for tokens you already hold.

### A player's token

When a player links their account with Log in with OPEN, your application gets a token for that player. It can hold only `profile:read` and `ratings:read`, whichever Scope Set your application has. It can never submit or change a match.

The OPEN app does not have the page where a player agrees to this yet (openpickleball/frontend#520). Until it does, no player can finish Log in with OPEN, so you cannot get a player's token.

With `ratings:read`, that token reads the ratings of any player OPEN shares with partners, as your own token does. It opens no extra data about the player who linked.

<!-- guides:start -->
The [integration guide](guides/integration.md#2-get-an-access-token) shows how to get a token, and the [account linking guide](guides/account-linking.md) covers Log in with OPEN.
<!-- guides:end -->

## What each operation returns

Every operation here needs an access token. The "Returns" column names the object in a successful answer, and the [next table](#every-field-you-can-get) lists its fields.

| Operation | Scope | What it does | Returns |
| --- | --- | --- | --- |
| `GET /api/v1/partner/players/{code}/ratings` | `ratings:read` | Reads one player's current ratings. | `PlayerRatingsOut` |
| `GET /api/v1/partner/players/{code}/rating-history` | `ratings:read` | Lists the changes to one player's ratings, newest first. | `PagedPartnerRatingHistoryItemOut` |
| `GET /api/v1/partner/ratings` | `ratings:read` | Looks up the ratings of many players. | `PartnerRatingsOut` |
| `POST /api/v1/partner/ratings/lookup` | `ratings:read` | The same lookup, with the players in the body. It only reads. | `PartnerRatingsOut` |
| `GET /api/v1/partner/matches` | `matches:read` | Lists the matches your application submitted. | `PagedSubmittedMatchOut` |
| `GET /api/v1/partner/matches/{code}` | `matches:read` | Reads one match your application submitted. | `SubmittedMatchOut` |
| `POST /api/v1/partner/matches` | `matches:write` | Submits one match. | `SubmittedMatchOut` |
| `PATCH /api/v1/partner/matches/{code}` | `matches:write` | Corrects a match: voids it and records a new one. | `SubmittedMatchOut` |
| `DELETE /api/v1/partner/matches/{code}` | `matches:write` | Voids a match. | Nothing |
| `POST /api/v1/partner/matches/bulk` | `matches:write` | Submits many matches. | `PartnerBulkSubmissionOut` |
| `POST /api/v1/partner/matches/bulk/check` | `matches:write` | Checks many matches and records none. | `PartnerBulkCheckOut` |
| `GET /api/v1/partner/organizers` | `matches:read` or `matches:write` | Lists the Organizers your application acts for. | A list of `PartnerOrganizerOut` |
| `GET /api/v1/me` | `profile:read` | Reads which player linked their account. | `LinkedPlayerOut` |
| `PUT /api/v1/me/platform-link` | `profile:read` | Records your own ID for the player who linked. | `PlatformLinkOut` |

### Every field you can get

The [API reference](api/index.md) says what each field means. An error answer has its own body, described on the [error codes](error-codes.md) page.

| Object | Fields |
| --- | --- |
| `PlayerRatingsOut` | `code`, `profile_url`, `demonstration`, `ratings` |
| `RatingOut` | `rating`, `reliability`, `reliability_level`, `imported_reliability`, `provisional`, `established`, `official`, `demonstration`, `spec_version`, `updated_at`, `matches_played`, `last_played` |
| `PagedPartnerRatingHistoryItemOut` | `items`, `count` |
| `PartnerRatingHistoryItemOut` | `rating_format`, `kind`, `rating`, `delta`, `reliability`, `reliability_level`, `imported_reliability`, `provisional`, `established`, `official`, `demonstration`, `spec_version`, `recorded_at` |
| `PartnerRatingsOut` | `demonstration`, `results` |
| `PartnerRatingResultOut` | `player`, `platform_player_id`, `found`, `code`, `profile_url`, `ratings` |
| `PagedSubmittedMatchOut` | `items`, `count` |
| `SubmittedMatchOut` | `code`, `external_id`, `status`, `held`, `event`, `club`, `played_on`, `location`, `format`, `scoring_type`, `best_of`, `game_target`, `win_by`, `score_cap`, `team_a`, `team_b`, `games`, `event_label`, `bracket_label`, `created_at`, `correction` |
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
| `PlatformLinkOut` | `player`, `platform_player_id` |

## What OPEN never shares

No partner operation returns any of these, with any scope:

- a player's name or email
- their birth year and month, or their age
- their gender division
- their city or region
- their picture

You accept these sharing rules when you register your application.

OPEN also keeps doubles category stats (mixed, men's, and women's) out of partner answers. A category stat would reveal a player's gender division. You get `singles` and `doubles` only, which are the two official OPEN ratings.

## Which players OPEN shares

OPEN shares a player with partners while their account is active and their birth year and month are on file.

Players aged 13 to 17 are shared like adults. A rating is an assessment of skill at a game, and one standard has to work the same way for every player whose matches count. Their stricter privacy settings inside OPEN stay as they are. Those settings decide what other players see. A partner gets no more about a player aged 13 to 17 than about an adult.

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
