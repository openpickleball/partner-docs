---
description: How an organizer fills in and uploads a CSV file of match results, with a template, the 22 columns, the rules, and how to fix a row that fails.
---

# Match results CSV

Organizers can send match results to OPEN in one CSV file, with one row for each match. You can make the file in any spreadsheet program.

[Download the template](match-results-template.csv){ download="match-results-template.csv" }. It has the header row and four made-up matches.

## Quick start

1. Get the OPEN player ID of every player in your results. It looks like `P-Z06Z-RMX0`.
2. Open the template. Keep the header row, and replace the made-up matches with yours, in the order they were played.
3. Save the file as CSV, with UTF-8 encoding.
4. In OPEN, open the Event the matches belong to and upload the file.
5. Read the report. It lists every row and says what to fix.

OPEN records the rows that pass, even when other rows fail. Fix the failed rows and upload the same file again: the rows already recorded show as duplicates and are not recorded twice.

Upload each match within 30 days of the day it was played. OPEN cannot take it after that.

## Example

This is the header, one doubles match, and one singles match from the template:

```csv
matchType,scoreType,event,date,playerA1,playerA1Id,playerA2,playerA2Id,playerB1,playerB1Id,playerB2,playerB2Id,teamAGame1,teamBGame1,teamAGame2,teamBGame2,teamAGame3,teamBGame3,teamAGame4,teamBGame4,teamAGame5,teamBGame5
D,SIDEOUT,Spring Ladder Round 1,2026-04-11,Avery Lindqvist,P-Z06Z-RMX0,Jordan Pellworth,P-8T34-SA1Q,Riley Mossbank,P-TGK9-WK41,Casey Quarrington,P-325K-X1J4,11,7,9,11,11,6,,,,
S,SIDEOUT,Spring Singles,2026-04-12,Jamie Holtmere,P-YPQ7-4DDJ,,,Robin Halewick,P-P8X1-ZJSN,,,11,9,,,,,,,,
```

In the first match, Avery and Jordan (Team A) beat Riley and Casey (Team B) 11-7, 9-11, 11-6. In the second, Jamie beat Robin 11-9. The cells for second players and for games not played are empty.

## Columns

The file needs all 22 columns, in this order. "Required" says which cells you must fill in.

| Column | Required | What to enter |
| --- | --- | --- |
| `matchType` | Yes | `S` for singles or `D` for doubles. |
| `scoreType` | Yes | `SIDEOUT` for side-out scoring or `RALLY` for rally scoring. |
| `event` | No | A short label, such as a round or a bracket. One line, at most 200 characters. |
| `date` | Yes | The date played, as `YYYY-MM-DD`. |
| `playerA1` | No | The name of Team A's first player. |
| `playerA1Id` | Yes | The OPEN player ID of Team A's first player. |
| `playerA2` | No | The name of Team A's second player. Leave empty in singles. |
| `playerA2Id` | Doubles only | The OPEN player ID of Team A's second player. Leave empty in singles. |
| `playerB1` | No | The name of Team B's first player. |
| `playerB1Id` | Yes | The OPEN player ID of Team B's first player. |
| `playerB2` | No | The name of Team B's second player. Leave empty in singles. |
| `playerB2Id` | Doubles only | The OPEN player ID of Team B's second player. Leave empty in singles. |
| `teamAGame1`, `teamBGame1` | Yes | Each team's points in game 1. |
| `teamAGame2`, `teamBGame2` | If played | Each team's points in game 2. |
| `teamAGame3`, `teamBGame3` | If played | Each team's points in game 3. |
| `teamAGame4`, `teamBGame4` | If played | Each team's points in game 4. |
| `teamAGame5`, `teamBGame5` | If played | Each team's points in game 5. |

Capital and small letters are the same in the header, in `matchType`, and in `scoreType`.

A standard external rating system's export uses the same 22 columns, so you can use that file here once its player ID columns hold OPEN player IDs. Its header may stay as it is: an ID column's name can have extra letters, digits, or underscores before `Id`, such as `playerA1RatingId`.

## Rules

### Players and IDs

- Every player needs an OPEN player ID. Another system's player IDs do not work.
- You can leave out the `P-` and the hyphens, and use small letters.
- Names are optional. OPEN finds the player by the ID and uses the name only to check it. If the name differs from the player's display name in OPEN, the report shows a warning and the match is still recorded.
- If you enter a name, enter that player's ID too. A name alone fails the row.

### Dates

- Enter dates as `2026-04-11`. `04/11/2026` fails. A spreadsheet program may change how your dates look when you open or save a CSV file, so check them before you upload.
- The date cannot be in the future, and must fall within the Event's start and end dates.
- The date cannot be more than 30 days before the day you upload the file, counted in UTC. This holds even when the Event is longer, so upload a long Event's results as it goes. The dates in the template and on this page are examples only.

### Scores

- Enter whole numbers, using digits only.
- Enter games in the order they were played, starting with game 1. Leave the cells for games not played empty.
- Enter both teams' points for every game played.
- A game is won by 2 or more points at the game target, or by exactly 2 points past it. With a target of 11, 11-4, 11-9, and 13-11 are valid. 11-10 and 15-10 are not. The upload form has no choice yet for games won by 1 point or games with a score cap.
- Enter the whole match. The winner must have won 1, 2, or 3 games, more than the other team, and must have won the last game. OPEN works out from the games whether the match was best of 1, 3, or 5.

### The file

- Put matches in the order they were played. OPEN uses the row order for matches on the same day.
- The file can be up to 1 MiB and have up to 1000 match rows. Split a larger one into several files.
- Blank rows are skipped.
- Add no columns of your own, such as notes after the last column.
- A name with a comma needs double quotes around it, as in `"O'Nealy, Morgan"`. A spreadsheet program adds them for you.

## What you choose when you upload

These apply to every match in the file:

- **Event**: the OPEN Event the matches belong to. The `event` column is only a label and does not choose it.
- **Location**: optional, such as a court or park.
- **Game target**: the points a game is played to: 11, 15, or 21. It is 11 unless you change it. If your matches used different targets, upload one file for each target.

OPEN may also ask you to confirm your two-factor sign-in again before it takes the file.

Upload your results within 30 days of the day each match was played. OPEN fails an older row, and refuses the whole file when the Event ended more than 30 days ago. The days are counted in UTC.

You can upload matches you played in yourself.

## What the report says

Each match row gets one result:

- **Recorded**: the match is in OPEN. The report gives its OPEN Code.
- **Duplicate**: the same match is already in OPEN, or is waiting for players to confirm it. Nothing new is recorded. A match played more than 30 days before the upload shows as failed instead (`too_old`), even when OPEN already has it.
- **Failed**: the match was not recorded. The report gives the reasons and names the columns to look at.

A recorded row can still have a warning:

- The name differs from the player's display name (`name_mismatch`). Check that the ID belongs to the right player.
- The match may repeat another one (`possible_duplicate`): the same two teams on the same date, with other scores. It does not count until it is reviewed.

While an organizer is in its trial period, its recorded matches wait until a player on each team confirms them or a moderator releases them. They do not count before that.

## Fix a row that failed

Row numbers match your spreadsheet's, so the first match under the header is normally row 2. In a text editor, a cell with a line break takes up more than one line but is still one row, so the row numbers after it are lower than the line numbers.

| What went wrong | How to fix it | Code |
| --- | --- | --- |
| `matchType` or `scoreType` has a value OPEN does not know. | Enter `S` or `D` in `matchType`, and `SIDEOUT` or `RALLY` in `scoreType`. | `invalid_choice` |
| The number of players does not fit `matchType`. | Enter one player a team for `S`, or two for `D`. | `team_size` |
| No player has this ID, or the player's account is closed. | Check the ID with the player. | `unknown_player` |
| A player has a name but no ID. | Enter the player's OPEN player ID. | `missing_player_id` |
| The same player is on a team twice. | Correct one of the team's two IDs. | `duplicate_player` |
| The same player is on both teams. | Correct the ID on the wrong team. | `player_on_both_teams` |
| The date is not a real date in the form `YYYY-MM-DD`. | Enter it like `2026-04-11`. | `invalid_date` |
| The date is in the future. | Enter the date the match was played. | `future_date` |
| The match was played more than 30 days before you uploaded the file. | Check the date. If it is right, OPEN cannot take the match, unless an earlier upload already recorded it. | `too_old` |
| The date is before the Event starts or after it ends. | Correct the date, or upload the match to the right Event. | `outside_event_dates` |
| A score is not a whole number, such as `abc`, `+9`, or `9.5`. | Enter digits only. | `invalid_score` |
| A score is below zero. | Enter the points the team scored. | `negative_score` |
| A game is tied, such as 11-11. | Enter the final score. | `tie` |
| The winner of a game did not reach the game target, such as 9-7 with a target of 11. | Correct the score, or choose the right game target. | `target_not_reached` |
| The winner of a game reached the game target but won by only 1 point, such as 11-10 with a target of 11. | Enter the final score. | `not_won_by_two` |
| A game went past the game target, but the winner did not win by exactly 2 points, such as 15-10 or 12-11 with a target of 11. | Correct the score, or choose the right game target. | `played_past_target` |
| A game has only one team's score. | Enter the other team's score. | `incomplete_game` |
| A game is empty, but a later game has scores. | Enter the missing game, or move the later games up. | `missing_game` |
| The row has no scores. | Enter the games. | `no_games` |
| The games do not decide the match: the winner is not clear, or a game comes after the match was won. | Enter every game of the match, in order, and no others. | `cannot_infer` |
| The `event` label is too long. | Shorten it to 200 characters. | `too_long` |
| The row has something after the last column. | Clear the cells past column 22. | `extra_columns` |

One mistake can hide another, so a row you fixed can fail again for a new reason. For example, when a score is missing or is not a whole number, OPEN still looks for the same problem in the later games. It does not check those games for ties or against the game target, or work out who won the match, until you fix it.

Three more codes can appear with no column named:

- `invalid`: the `event` label has a line break, a tab, or another control character in it. Type the label again on one line.
- `forbidden`: you may not submit matches for this Event.
- `voided`: the row's match was voided.

Change only the rows that failed. An upload never corrects a match that is already recorded:

- If you change its score, OPEN records a second match and holds both as possible duplicates. Neither counts until they are reviewed.
- If you change its date or a player, OPEN records a new match, and the earlier one stays.

## When the whole file is refused

| What happened | What to do | Code |
| --- | --- | --- |
| The file is not saved as UTF-8. | Save it again as CSV with UTF-8 encoding. | `not_utf8` |
| The file is not valid CSV. | Look for a double quote that is never closed, or text right after a closing quote. | `malformed` |
| The header does not match. | Copy the header row from the template. | `bad_header` |
| The file has no match rows. | Add your matches below the header. | `no_rows` |
| The file has more than 1000 match rows. | Split it into smaller files. | `too_many_rows` |
| OPEN could not finish the file within three days. | Upload it again. | `expired` |
| A moderator voided the upload or your matches. | Find out why before you upload the file again. | `voided` |

OPEN refuses a file when you send it, and records nothing, in two more cases:

- The file is larger than 1 MiB. Split it into smaller files.
- The Event ended more than 30 days ago (`change_window_closed`).

With the first five codes, no row was recorded. With `expired`, the rows handled before it stopped stay recorded, and show as duplicates when you upload the file again. With `voided`, the report can still show rows as recorded although their matches were voided.

## For developers

The [submission format](submission-format.md#csv-columns) maps each column to its API field.

!!! note "License and source"

    This page and the template are licensed under [Apache-2.0](https://github.com/openpickleball/partner-docs/blob/main/LICENSE-APACHE), not the CC BY 4.0 of the site's other text. The page is adapted from the backend's [CSV results format](https://github.com/openpickleball/backend/blob/v0.2.0/docs/csv-format.md), and the template is copied from the same release.
