---
description: How an organizer fills in and uploads a CSV file of match results, with a template, the columns, the rules, how to check a file first, and how to fix or void one.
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

OPEN records the rows that pass, even when other rows fail. Fix the failed rows and upload the same file again: the rows already recorded show as duplicates and are not recorded twice. If you changed a match on OPEN since then, [change the file first](#before-you-upload-a-file-again).

Upload each match within 30 days of the day it was played. OPEN cannot take it after that.

## Example

This is the header, one doubles match, and one singles match from the template:

```csv
matchType,scoreType,event,date,playerA1,playerA1Id,playerA2,playerA2Id,playerB1,playerB1Id,playerB2,playerB2Id,teamAGame1,teamBGame1,teamAGame2,teamBGame2,teamAGame3,teamBGame3,teamAGame4,teamBGame4,teamAGame5,teamBGame5,matchNumber
D,SIDEOUT,Spring Ladder Round 1,2026-04-11,Avery Lindqvist,P-Z06Z-RMX0,Jordan Pellworth,P-8T34-SA1Q,Riley Mossbank,P-TGK9-WK41,Casey Quarrington,P-325K-X1J4,11,7,9,11,11,6,,,,,1
S,SIDEOUT,Spring Singles,2026-04-12,Jamie Holtmere,P-YPQ7-4DDJ,,,Robin Halewick,P-P8X1-ZJSN,,,11,9,,,,,,,,,3
```

In the first match, Avery and Jordan (Team A) beat Riley and Casey (Team B) 11-7, 9-11, 11-6. In the second, Jamie beat Robin 11-9. The cells for second players and for games not played are empty. The last cell is the match's own number.

## Columns

The file needs the first 22 columns, in this order. The last one, `matchNumber`, is optional: you may leave the whole column out. "Required" says which cells you must fill in.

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
| `matchNumber` | No | Your own number for the match, from 1 to 999999. It tells apart [two matches on one day](#two-matches-on-one-day). |

Capital and small letters are the same in the header, in `matchType`, and in `scoreType`.

A standard external rating system's export uses the first 22 columns, so you can use that file here once its player ID columns hold OPEN player IDs. Its header may stay as it is: an ID column's name can have extra letters, digits, or underscores before `Id`, such as `playerA1RatingId`. Leave `matchNumber` out of a file you also send to another system.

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

### Two matches on one day

The same two teams may play more than once on one day, such as a pool match and a medal match.

- **With different scores**, list both matches in one file. Both count, with or without numbers.
- **With the same scores**, give each match its own `matchNumber`. Without numbers, OPEN takes the second row for the first one sent twice, and reports it as a duplicate.
- **One number for one match.** The simplest way is to number every row of the Event once, 1, 2, 3, and to keep those numbers in every upload.
- **List every match.** If one of the two matches is already in OPEN, upload a file that lists both. A new number alone, for scores OPEN already has, is reported as a duplicate.
- **Use digits only.** `1.0`, `0`, and `A` fail.

Number matches, not copies of a row. OPEN cannot see these mistakes, and both rows then count:

- one match in two rows with different scores, such as an old row left beside the corrected one;
- one match in two rows with the same scores and two numbers;
- a wrong score that somebody else sent, listed beside the right one.

Keep one row for each match. A player can dispute a wrong one.

While a match is disputed, no number tells another row apart from it. A row with the same scores is a duplicate, and one with other scores is recorded but does not count yet. A score that a dispute took away does not come back when you upload it again.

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

## Check a file first

OPEN can check a file and record nothing. The answer is the report the upload would give now, with the same results, reasons, and warnings. OPEN does not keep the file, so upload it afterward to record the matches.

"Recorded" in a check means that the row would be recorded. A match, a player, or the Event can change before you upload, so the upload's own report is the one that counts.

The operation is `POST /api/v1/organizer/events/{code}/results-files/preview`. It takes the same file and choices as the upload, from the same people, until the same day.

## What the report says

Each match row gets one result:

- **Recorded**: the match is in OPEN. The report gives its OPEN Code.
- **Duplicate**: the same match is already in OPEN, or is waiting for players to confirm it. Nothing new is recorded. When the row may be a second match with the same scores, the message says how to use `matchNumber`. A match played more than 30 days before the upload shows as failed instead (`too_old`), even when OPEN already has it.
- **Failed**: the match was not recorded. The report gives the reasons and names the columns to look at.

A recorded row can still have a warning:

- The name differs from the player's display name (`name_mismatch`). Check that the ID belongs to the right player.
- The match may repeat another one (`possible_duplicate`): the same two teams on the same date, with other scores, and your file does not list that match too. It does not count until the people behind both matches vouch for them, or one of the two is voided.

A player may have reported one of your matches too. While the other team has not confirmed that report, your row is recorded and counts. There are two exceptions, where a report with the same scores makes your row a duplicate: while your organizer is in its trial period, and when you played in the match yourself.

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
| `matchNumber` is not a whole number from 1 to 999999, such as `1.0`, `0`, or `A`. | Enter digits only, or leave the cell empty. | `invalid_match_number` |
| `matchNumber` already belongs to a match of the same teams on the same date with other scores. The report shows this row as a duplicate, not as failed. | For another match, use a new number and list both matches. For a wrong score, correct the match on OPEN. | `match_number_used` |
| The row has something after the last column. | Clear the cells past the last column of the header. | `extra_columns` |

One mistake can hide another, so a row you fixed can fail again for a new reason. For example, when a score is missing or is not a whole number, OPEN still looks for the same problem in the later games. It does not check those games for ties or against the game target, or work out who won the match, until you fix it.

Three more codes can appear with no column named:

- `invalid`: the `event` label has a line break, a tab, or another control character in it. Type the label again on one line.
- `forbidden`: you may not submit matches for this Event.
- `voided`: the row's match was voided.

### Before you upload a file again

An upload never corrects or removes a match that is already recorded. Correct or void the match on OPEN, then make the same change in the file. The same file, unchanged, adds nothing new while its matches stay as they were recorded.

- **You change a score in the file only.** With the number it had before, the row is a duplicate (`match_number_used`). With no number, OPEN records a second match and holds both as possible duplicates. With a new number, it is another match, and both can count. Never use a new number to fix a score.
- **You change a date or a player in the file only.** OPEN records a new match, and the earlier one stays. Both count.
- **You corrected a score on OPEN, and the file has the old one.** With its number, the row is a duplicate. Without numbers, the old score is recorded again, and both matches are held.
- **You corrected a date or a player on OPEN, and the file has the old one.** The row is recorded again as it was, and both count.
- **You voided a match on OPEN, and the file still lists it.** The row is recorded again and counts. Take it out of the file.

## When the whole file is refused

| What happened | What to do | Code |
| --- | --- | --- |
| The file is not saved as UTF-8. | Save it again as CSV with UTF-8 encoding. | `not_utf8` |
| The file is not valid CSV. | Look for a double quote that is never closed, or text right after a closing quote. | `malformed` |
| The header does not match. | Copy the header row from the template. | `bad_header` |
| The file has no match rows. | Add your matches below the header. | `no_rows` |
| The file has more than 1000 match rows. | Split it into smaller files. | `too_many_rows` |
| OPEN could not finish the file within three days. | Upload it again. | `expired` |
| Your organizer or a moderator voided the upload while OPEN was reading it, or a moderator voided your matches. | Find out why before you upload the file again. | `voided` |

OPEN refuses a file when you send it, and records nothing, in two more cases:

- The file is larger than 1 MiB. Split it into smaller files.
- The Event ended more than 30 days ago (`change_window_closed`).

With the first five codes, no row was recorded. With `expired`, the rows handled before it stopped stay recorded, and show as duplicates when you upload the file again. With `voided`, the report can still show rows as recorded although their matches were voided.

## See an Event's files

OPEN keeps a list of the results files of each Event, newest first, with each file's status and how many of its rows were recorded, were duplicates, or failed. Every member of the organizer who may manage the Event's matches can see it, also after the upload closes. Only the member who uploaded a file can read its report.

You can also list the matches a file recorded, as they are now, in the order of the file. A match that was corrected later shows as voided, and the match that replaced it is not listed with the file.

The operations are `GET /api/v1/organizer/events/{code}/results-files` and, with `results_file` set to the file's OPEN Code, `GET /api/v1/organizer/events/{code}/matches`.

## Void a file

If you uploaded the wrong file, OPEN can void all the matches it recorded at once. Any member who may manage the Event's matches can do it, until 30 days after the Event's end date, counted in UTC. It needs a reason and a recent two-factor sign-in. Never name a player in the reason: it is kept in a log that cannot be erased. A voided match stays on record and no longer counts.

1. Void the file. If OPEN is still reading it, OPEN stops first and records no more rows.
2. Wait until the void has finished. Until then, a row of your new file can still be a duplicate of an old match.
3. Upload the right file.

Check these first:

- **Matches played more than 30 days ago.** They can be voided, but OPEN will not take them again in a new file (`too_old`). Correct those matches instead of voiding the file. You cannot correct a match during your organizer's trial period, or one recorded during it.
- **Matches you may not void.** They stay as they are, and OPEN counts them as refused. One case is a match you played in yourself that is or was disputed: another member can void it. During your organizer's trial period, and for a match recorded during it, only a match still waiting for players is voided.
- **Matches you corrected before.** The match that replaced one of them keeps counting. OPEN lists those matches, so you can void each one that is wrong too.

Each player gets one email about all their matches in the file. A player can dispute the void of a match for 30 days, unless the void settled a dispute.

The operation is `POST /api/v1/organizer/results-files/{code}/void`. A `GET` on the same path shows how far the void is.

## For developers

The [submission format](submission-format.md#csv-columns) maps each column to its API field. The operations on this page are for a signed-in organizer, not for a partner application's token.

!!! note "License and source"

    This page and the template are licensed under [Apache-2.0](https://github.com/openpickleball/partner-docs/blob/main/LICENSE-APACHE), not the CC BY 4.0 of the site's other text. The page is adapted from the backend's [CSV results format](https://github.com/openpickleball/backend/blob/v0.3.0/docs/csv-format.md), and the template is copied from the same release.
