# Field mapping

How a typical platform's match data maps to OPEN's submission format, version 1: the one payload that `POST /api/v1/partner/matches`, `POST /api/v1/partner/matches/bulk`, and `POST /api/v1/partner/matches/bulk/check` take. The full rules are on the partner docs' [submission format](https://partner.openpb.org/submission-format/) page. A check in the partner-docs repository fails when a field below is not in the released API's match schema, when `Required` disagrees with it, or when a field of the schema is missing here.

`OPEN field` names a field of the match. `team_a[]` means each player in `team_a`, and `games[]` each game.

| Your platform's data | OPEN field | Required | Notes |
| --- | --- | --- | --- |
| Your match ID | `external_id` | yes | Unique per application, 1 to 128 characters. It makes a resend safe. Never reuse it for a different match. |
| Event or league ID | `event` | yes | The OPEN Code of an Event of a verified Organizer that owns or granted your application. |
| Club or venue ID | `club` | no | A Club's OPEN Code. The Club must have granted the Event's Organizer. |
| Venue or court name | `location` | no | A place's name, never a street address. |
| Match date | `played_on` | yes | `YYYY-MM-DD`, with no time. Not in the future, and within the Event's dates. |
| Singles or doubles | `format` | yes | `singles` or `doubles`. |
| Players of the first team | `team_a` | yes | A list: one player for singles, two for doubles. |
| Players of the second team | `team_b` | yes | The same, for the other team. |
| A player's ID on your platform | `team_a[].platform_player_id` | no | Counts only through a confirmed link. Send it or `code`, exactly one per player. |
| A player's OPEN Code | `team_a[].code` | no | Such as `P-7K3M-QX9H`. Send it or `platform_player_id`, exactly one per player. |
| Player names | None | no | Never sent. OPEN never finds or creates a player by name. |
| Each game's score | `games` | yes | A list of the games played, in order of play: 1 to 5 games. More than 20 entries are refused before the games are read. |
| First team's points in a game | `games[].team_a` | yes | A whole number. |
| Second team's points in a game | `games[].team_b` | yes | A whole number. |
| Scoring type | `scoring_type` | no | `side_out` (the default) or `rally`. |
| Points to win a game | `game_target` | no | 11 (the default), 15, or 21, one for the whole match. |
| Best-of | `best_of` | no | 1, 3, or 5. OPEN works it out from the games when left out. |
| Round or division name | `event_label` | no | Free text, at most 200 characters. |
| Bracket name | `bracket_label` | no | Free text, at most 200 characters. |
| A rating | None | no | Never sent. OPEN rates players from their matches. |
| Anything else | None | no | OPEN ignores keys it does not know. |

`team_b[]` takes the same player fields as `team_a[]`.
