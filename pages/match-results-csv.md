---
description: How an organizer fills in and uploads a CSV file of match results, with what to set up first, a template, the columns, the rules, how to check a file first, and how to fix or void one.
---

# Match results CSV

[Organizers](glossary.md#organizer) can send match results to OPEN in one CSV file, with one row for each match. You can make the file in any spreadsheet program.

You need no partner application, no [API key](glossary.md#api-key), and no developer to do this. You do need an organizer that OPEN has verified: [Before you start](#before-you-start) has the steps. You upload the file on a screen in the OPEN app. A [partner application](getting-approved.md) is only for software that sends matches or reads ratings through the [API](glossary.md#api).

[Download the template](match-results-template.csv){ download="match-results-template.csv" }. It has the header row and four made-up matches.

## Before you start

!!! warning "Set up now, and send results when the pilot opens"

    You can do these steps now. Wait for [the pilot](index.md#the-pilot) to open before you send match results. OPEN cannot take a match more than 30 days after it was played, so do not save up older results while you wait. No official OPEN rating is live. Pilot ratings are unofficial and can change. Confirmed matches sent during the pilot carry over and count toward official ratings. Sandbox matches never do.

Do these steps once, in this order. After that, you only create [Events](glossary.md#event) and upload files.

1. **Create an account.** [Sign up](https://app.openpb.org/account/signup), open the link in the email OPEN sends you, and sign in.
2. **Create your organizer.** [Open the form](https://app.openpb.org/organizer/new), or choose **Settings**, then **Become an organizer**. An organizer is the league, club, or group that runs the events. It is separate from a [club](glossary.md#club) on OPEN, so if you run both a club and a league, you create a club and an organizer. Enter its name and choose **Create organizer**.
3. **Turn on [two-factor sign-in](glossary.md#two-factor-sign-in).** [Open the page](https://app.openpb.org/profile/two-factor), or choose **Settings**, **Password and security**, then **Two-factor authentication**. Scan the QR code with an authenticator app, enter the code it shows, and choose **Turn on**. Save the recovery codes: OPEN shows them only once. You need two-factor sign-in to apply for verification, create Events, and upload results.
4. **Have a club allow your organizer.** OPEN can verify you only when a club you run events for has allowed your organizer.
    - Give the club your organizer's [OPEN Code](glossary.md#open-code). It starts with `G`, and is on [Organize](https://app.openpb.org/organizer) under **Your organizers**.
    - An admin of the club opens the club from **Organize**, chooses **Manage organizers**, enters your code, and chooses **Allow organizer**. The admin needs two-factor sign-in too.
    - If the club is not on OPEN yet, somebody who runs it [creates it](https://app.openpb.org/clubs/new). That can be you: if you run the club too, create it and allow your own organizer.
    - Ask for the club's OPEN Code, which starts with `C`. You need it in the next step. Somebody who runs the club finds it on the club's page: open the club from **Organize**.
5. **Apply for verification.** On [Organize](https://app.openpb.org/organizer), choose **Apply** next to your organizer's name. Fill in the form and choose **Send for review**. A [moderator](glossary.md#moderator) reads it and may ask you a question. There is no set time for a decision. The form asks for:
    - links to public pages that list your past or upcoming events, at least one, each starting with `https://`,
    - about how many events and matches you have in a month,
    - how you will send results: choose **A CSV results file, uploaded here**,
    - the OPEN Code of each club you run events for,
    - your word on three things: every result is real, no player in your events is under 13, and OPEN may [void](glossary.md#void) your results and take away verification if these are not true.

    You cannot send the form without a link. If no public page lists your events, put one up first, or email `info@openpb.org` and ask what you can use.

6. **Create the Event.** Once OPEN has verified your organizer, open [Organize](https://app.openpb.org/organizer) and choose **New Event**. Enter its name, kind, start date, and end date, and choose **Create Event**. Every match in your file must fall within those dates.

A newly verified organizer starts in a [new organizer review period](glossary.md#review-period), which the OPEN app and the API call a trial period. Its matches do not count until a player on each team confirms them or a moderator [releases](glossary.md#release-a-match) them. [What the report says](#what-the-report-says) has more.

OPEN normally emails each player a link to the match, where they confirm or [dispute](glossary.md#dispute) the score. The email can take an hour or more, and players cannot turn it off. The match is also in their matches in the OPEN app, marked **Needs your confirmation**, until somebody on their team confirms it.

If you join an organizer that is already on OPEN, one of its admins invites you. Turn on two-factor sign-in. You may also have to wait before you can upload.

If you are stuck, email `info@openpb.org`, and never put a player's details or a password in the email.

### Your players

Every player in your file needs their own OPEN account. OPEN cannot take a row for a player who has none, so ask your players to [sign up](https://app.openpb.org/account/signup) before you send results.

An OPEN player ID is the player's **OPEN Code**. This page and the file use the first name, and the app uses the second. A player finds it on [Home](https://app.openpb.org/) after signing in, next to a button that copies it. It starts with `P`, as in `P-Z06Z-RMX0`.

Simple view does not show the code. A player who uses Simple view first chooses **Use the standard view** at the bottom of Home. That opens **Settings**, so the player then goes back to **Home**.

## Quick start

1. Get the OPEN player ID of every player in your results. That is their OPEN Code. It looks like `P-Z06Z-RMX0`. [Your players](#your-players) says where they find it.
2. Open the template. Keep the header row, and replace the made-up matches with yours, in the order they were played.
3. Save the file as CSV, with [UTF-8](glossary.md#utf-8) encoding. In current versions of Excel, choose the file type **CSV UTF-8** when you save. Google Sheets always uses UTF-8 when you download a CSV file.
4. In the app, open [Organize](https://app.openpb.org/organizer) and choose **Upload results** on the Event the matches belong to. Choose your file and [the options](#what-you-choose-when-you-upload), then choose **Check the file**.
5. Read the review. Nothing is recorded yet. To record the matches under **Ready**, choose the button that starts with **Record**, such as **Record 12 matches**. Do this only once [the pilot](index.md#the-pilot) has opened.
6. Read the report. It lists every row and says what to fix.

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
- The date cannot be more than 30 days before the day you upload the file, counted in [UTC](glossary.md#utc). This holds even when the Event is longer, so upload a long Event's results as it goes. The dates in the template and on this page are examples only.

### Scores

- Enter whole numbers, using digits only.
- Enter games in the order they were played, starting with game 1. Leave the cells for games not played empty.
- Enter both teams' points for every game played.
- A game is won by 2 or more points at the game target, or by exactly 2 points past it. With a target of 11, 11-4, 11-9, and 13-11 are valid. 11-10 and 15-10 are not.
- If you play to win by 1, choose **Win by** 1 when you upload. A game is then won by 1 or more points at the game target, or by exactly 1 point past it. With a target of 11, 11-10 and 12-11 are valid. 13-11 is not.
- If your games have a score cap, enter it when you upload. A game then ends at the cap, even when the winner leads by only 1 point. With a target of 11, win by 2, and a cap of 15, 15-14 and 15-13 are valid. 16-14 is not, because it goes past the cap. 15-12 is not, because that game would have ended before 15.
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
- The file can be up to 1 MiB (about 1 million characters) and have up to 1000 match rows. Split a larger one into several files.
- Blank rows are skipped.
- Add no columns of your own, such as notes after the last column.
- A name with a comma needs double quotes around it, as in `"O'Nealy, Morgan"`. A spreadsheet program adds them for you.

## What you choose when you upload

These apply to every match in the file:

- **Event**: the OPEN Event the matches belong to. The `event` column is only a label and does not choose it.
- **Location**: optional, such as a court or park.
- **Game target**: the points a game is played to: 11, 15, or 21. It is 11 unless you change it. If your matches used different targets, upload one file for each target.
- **Win by**: the points a team must lead by to win a game: 2 or 1. It is 2 unless you change it.
- **Score cap**: optional, a score above the game target where a game ends, even without the win by margin. Leave it empty if your games have no cap.

**Win by** and **Score cap** are behind **Win by and score cap** on the form. Choose that line to open them. Matches played by different rules need a file each.

OPEN may also ask you to confirm your two-factor sign-in again before it takes the file.

Upload your results within 30 days of the day each match was played. OPEN fails an older row, and refuses the whole file when the Event ended more than 30 days ago. The days are counted in UTC.

You can upload matches you played in yourself.

## Check a file first

The app always checks a file before it records anything:

1. On [Organize](https://app.openpb.org/organizer), choose **Upload results** on the Event.
2. Choose the file and the options, then choose **Check the file**.
3. Read the review. **Ready** lists the rows that would be recorded. **Duplicates** lists the rows that would not be recorded because the report would call them a duplicate, each with the reason. [What the report says](#what-the-report-says) explains duplicates. **Can't record** lists the rows that failed, each with the reason.
4. To record the rows under **Ready**, choose the button that starts with **Record**. To record nothing, choose **Cancel**, fix the file, and check it again. When no row is ready, there is no **Record** button, and the app says that the file has nothing to record.

The review shows what the report would say now, with the same results, reasons, and warnings. OPEN does not keep a file that you only check.

A match, a player, or the Event can change between the check and the upload, so the upload's own report is the one that counts.

For developers: the operation is `POST /api/v1/organizer/events/{code}/results-files/preview`. It takes the same file and choices as the upload, from the same people, until the same day. In its answer, "recorded" means that the row would be recorded.

## What the report says

Each match row gets one result:

- **Recorded**: the match is in OPEN. The report gives its OPEN Code.
- **Duplicate**: nothing new is recorded, for one of two reasons. Either the same match is already in OPEN, is waiting for players to confirm it, or is in an earlier row of the file. Or the row's `matchNumber` already belongs to a match of the same teams on the same date with other scores: see `match_number_used` under [Fix a row that failed](#fix-a-row-that-failed). When the row may be a second match with the same scores, the message says how to use `matchNumber`. A match played more than 30 days before the upload shows as failed instead (`too_old`), even when OPEN already has it.
- **Failed**: the match was not recorded. The report gives the reasons and names the columns to look at.

A recorded row can still have a warning:

- The name differs from the player's display name (`name_mismatch`). Check that the ID belongs to the right player.
- The match may repeat another one (`possible_duplicate`): the same two teams on the same date, with other scores, and your file does not list that match too. It does not count until the people behind both matches [vouch](glossary.md#vouch) for them, or one of the two is voided.

A player may have reported one of your matches too. While the other team has not confirmed that report, your row is recorded and counts. There are two exceptions, where a report with the same scores makes your row a duplicate: while your organizer is in its review period, and when you played in the match yourself.

While an organizer is in its review period, its recorded matches wait until a player on each team confirms them or a moderator releases them. They do not count before that.

## Fix a row that failed

Row numbers match your spreadsheet's, so the first match under the header is normally row 2. In a text editor, a cell with a line break takes up more than one line but is still one row, so the row numbers after it are lower than the line numbers.

The app gives each reason in words and does not show the code. The codes are for developers.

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
| The winner of a game reached the game target but won by only 1 point, such as 11-10 with a target of 11. This fails only when win by is 2. | Enter the final score, or choose the right options. | `not_won_by_two` |
| A game went past the game target and did not end at a score cap, but the winner did not win by exactly the win by margin. With a target of 11, 15-10 and 12-11 fail when win by is 2, and 13-11 fails when win by is 1. | Correct the score, or choose the right options. | `played_past_target` |
| A game went past the score cap, such as 16-14 with a cap of 15. | Correct the score, or choose the right options. | `above_score_cap` |
| A game ended at the score cap, but the winner won by more than the win by margin, such as 15-12 with a target of 11, win by 2, and a cap of 15. | Correct the score, or choose the right options. | `capped_score_unreachable` |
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

- **You change a score in the file only.** With the number it had before, the row is a duplicate (`match_number_used`). With no number, OPEN records a second match and [holds](glossary.md#held) both as possible duplicates. With a new number, it is another match, and both can count. Never use a new number to fix a score.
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

1. On [Organize](https://app.openpb.org/organizer), choose the Event's name.
2. Find **Uploads** at the end of the page, and choose an upload.
3. The upload's page shows its matches as they are now, and how many rows failed. If you uploaded the file, it also shows each failed row with the reasons, and **Report** opens the report. Other members see only the number of failed rows.

OPEN keeps a list of the results files of each Event, newest first, with each file's status and how many of its rows were recorded, were duplicates, or failed. Every member of the organizer who may manage the Event's matches can see it, also after the upload closes. Only the member who uploaded a file can read its report.

You can also list the matches a file recorded, as they are now, in the order of the file. A match that was corrected later shows as voided, and the match that replaced it is not listed with the file.

For developers: the operations are `GET /api/v1/organizer/events/{code}/results-files` and, with `results_file` set to the file's OPEN Code, `GET /api/v1/organizer/events/{code}/matches`.

## Void a file

If you uploaded the wrong file, OPEN can void all the matches it recorded at once. Any member who may manage the Event's matches can do it, until 30 days after the Event's end date, counted in UTC. It needs a reason and a recent two-factor sign-in. Never name a player in the reason: it is kept in a log that cannot be erased. A voided match stays on record and no longer counts.

1. [Open the upload](#see-an-events-files) and choose **Void this upload**.
2. Enter the reason and choose **Void the upload**. If OPEN is still reading the file, OPEN stops first and records no more rows.
3. Wait until the page says **The void finished**. Until then, a row of your new file can still be a duplicate of an old match.
4. Choose **upload the right file** on the same page, and upload it.

Check these first:

- **Matches played more than 30 days ago.** They can be voided, but OPEN will not take them again in a new file (`too_old`). Correct those matches instead of voiding the file. You cannot correct a match during your organizer's review period, or one recorded during it.
- **Matches you may not void.** They stay as they are, and OPEN counts them as refused. One case is a match you played in yourself that is or was disputed: another member can void it. During your organizer's review period, and for a match recorded during it, only a match still waiting for players is voided.
- **Matches you corrected before.** The match that replaced one of them keeps counting. OPEN lists those matches, so you can void each one that is wrong too.

Each player gets one email about all their matches in the file. A player can dispute the void of a match for 30 days, unless the void settled a dispute.

For developers: the operation is `POST /api/v1/organizer/results-files/{code}/void`. A `GET` on the same path shows how far the void is.

## For developers

The [submission format](submission-format.md#csv-columns) maps each column to its API field. The operations on this page are for a signed-in organizer, not for a partner application's token.

!!! note "License and source"

    This page and the template are licensed under [Apache-2.0](https://github.com/openpickleball/partner-docs/blob/main/LICENSE-APACHE), not the CC BY 4.0 of the site's other text. The page is adapted from the backend's [CSV results format](https://github.com/openpickleball/backend/blob/v0.3.0/docs/csv-format.md), and the template is copied from the same release.
