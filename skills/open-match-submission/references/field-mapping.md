# Field mapping

How a typical platform's match data maps to OPEN's submission format, version 1: the one payload that `POST /api/v1/partner/matches`, `POST /api/v1/partner/matches/bulk`, and `POST /api/v1/partner/matches/bulk/check` take. The full rules are on the partner docs' [submission format](https://partner.openpb.org/submission-format/) page. A check in the partner-docs repository fails when a field below is not in the released API's match schema, when `Required` disagrees with it, or when a field of the schema is missing here.

`OPEN field` names a field of the match. `team_a[]` means each player in `team_a`, and `games[]` each game.

| Your platform's data | OPEN field | Required | Notes |
| --- | --- | --- | --- |
| Your match ID | `external_id` | yes | Unique per application, 1 to 128 characters. It makes a resend safe: use the same one for every retry, because a new one is another match, and both normally count. Never reuse it for a different match. |
| Event or league ID | `event` | no | The OPEN Code of an Event of a verified Organizer that owns or granted your application. Leave it out only when OPEN approved your application to send matches with no Event: without that approval, such a match gets 403 `forbidden`. Section 1 of the skill says how to ask for each. |
| Kind of play, for a match with no Event | `match_type` | no | `tournament`, `league`, or `rec_verified`. Send it only for a match with no `event`, where it is needed. With an `event` it is refused. |
| Club or venue ID | `club` | no | A Club's OPEN Code. The Club must have granted the Event's Organizer or, for a match with no Event, your application. |
| Venue or court name | `location` | no | A place's name, never a street address. |
| Match date | `played_on` | yes | `YYYY-MM-DD`, with no time. Not in the future, at most 30 days ago in UTC days, and within the Event's dates when there is an Event. |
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
| Margin to win a game | `win_by` | no | 2 (the default) or 1, one for the whole match. |
| Score a game stops at | `score_cap` | no | A score above `game_target` where a game ends whatever the margin, such as 15 for games to 11. No cap when left out. |
| Best-of | `best_of` | no | 1, 3, or 5. OPEN works it out from the games when left out. |
| Round or division name | `event_label` | no | Free text, at most 200 characters. |
| Bracket name | `bracket_label` | no | Free text, at most 200 characters. |
| A rating | None | no | Never sent. OPEN rates players from their matches. |
| Anything else | None | no | OPEN ignores keys it does not know. |

`team_b[]` takes the same player fields as `team_a[]`.
