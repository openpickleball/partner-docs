---
description: A plain introduction to OPEN and its pilot for club owners, league organizers, and founders, with which option fits you, what you need first, and what to do next.
---

# Start here

This page is for people who run a club, a league, or an app that players use. You need no technical background to read it. The [glossary](glossary.md) has each word again, in one place.

## What OPEN is

OPEN, the Open Pickleball Evaluation Network, is a free pickleball rating network run by volunteers. A rating is a number that says how well somebody plays. OPEN works it out from the results of their matches. Next to each rating, OPEN shows its **reliability**: how sure OPEN is of that number.

No company owns OPEN, and its code and its rating method are public. Results from every club, league, and app that sends them count toward the same ratings.

**What it is not yet:** OPEN is in early development, and it has no official ratings yet. Players can already record matches in the OPEN app, and the ratings they see there are pilot ratings.

## What the pilot means

The pilot is the first time that leagues and partner apps send real match results to OPEN. [Home](index.md#the-pilot) says when it opens.

!!! warning "Pilot ratings only"

    No official OPEN rating is live. Pilot ratings are unofficial and can change. Confirmed matches sent during the pilot carry over and count toward official ratings. Sandbox matches never do.

In other words:

- **Your matches count later.** A match you send during the pilot also counts toward official ratings once those start, as long as it is [confirmed](glossary.md#confirmed). Confirmed means that players on both teams agree with the result, or that OPEN trusts whoever sent it. When you are new, your matches wait for the players first.
- **The ratings can change.** Please do not use a pilot rating to decide who can enter an event.
- **Practice matches never count.** The [sandbox](glossary.md#sandbox) is a practice copy of OPEN, with made-up players, that a developer runs on their own computer.
- **Results stay on record.** A wrong match can stop counting, but OPEN keeps the record of it.

## Choose an option

| Option | Choose it if | Who does the work |
| --- | --- | --- |
| **Upload a CSV file** | You run a club or a league, and you have your results in a spreadsheet. A CSV file is a spreadsheet saved as plain text. | You. No developer needed. |
| **Show a rating card** | You have an app or a website where players have a profile, and you want to show their rating there. A rating card is a small panel that OPEN provides for web pages. | A web developer |
| **Read ratings** | You want the rating numbers inside your own screens. | A developer |
| **Send matches from your software** | Your software already holds the results, and you want it to send them to OPEN by itself. | A developer. This is the most work. |

You can use more than one. If you have no developer, upload a CSV file. Home [compares how much work each option is](index.md#compare-the-options).

The drawing shows the choice in the table. Two options send match results to OPEN, and two show ratings.

![Choosing an option. To send match results, upload a CSV file or send matches from your software. To show ratings, show a rating card or read ratings. The table above has the details.](images/choose-an-option.svg){ width="440" height="1099" }

## What you need first

**For every option, each player needs their own OPEN account.** OPEN cannot take a match when one of its players has none, and it has no rating for somebody without an account. Players [sign up](https://app.openpb.org/account/signup) for free and must be 13 or older. Each player then has an [OPEN Code](glossary.md#open-code), such as `P-7K3M-QX9H`, which tells OPEN who played.

**To upload a CSV file,** you also need an [organizer](glossary.md#organizer) that OPEN has verified. An organizer is the league, club, or group that runs the events. A [club](glossary.md#club) on OPEN must also allow your organizer. If you run the club too, you create both and allow it yourself. You create your organizer in the OPEN app, and [Before you start](match-results-csv.md#before-you-start) has each step. One rule to know early: no player in your events may be under 13.

The steps go in this order: you create your organizer, a club allows it, you ask OPEN to verify it, and a moderator reviews your request. Moderators are the volunteers who look after the network. Once OPEN has verified it, you can upload results when [the pilot](index.md#the-pilot) opens. These are only the main steps: [Before you start](match-results-csv.md#before-you-start) has the full list.

![The main steps to verify an organizer: you create it, a club on OPEN allows it, you ask OPEN to verify it, and a moderator reviews your request. Once OPEN has verified it, you can upload results when the pilot opens.](images/verify-an-organizer.svg){ width="440" height="627" }

**For the other three options,** you also need a developer, and OPEN's approval for your app. [Getting approved](getting-approved.md) is written for your developer. To send matches, you also need permission from each organizer whose results you send.

**A rating card needs a second approval,** for [Log in with OPEN](glossary.md#log-in-with-open). That is how a player connects their OPEN account to your app. Your developer [asks for it separately](getting-approved.md#approvals-you-ask-for-separately).

## Show ratings in your app

We recommend OPEN's rating card, on a player's profile in your app. It shows the player's current rating, with the label "Pilot rating" and the reliability.

A player's card appears once the player has signed in with OPEN from your app and connected their OPEN account to it. This is Log in with OPEN. Until then, show no card, and offer the player a way to connect.

**Rating cards are off for now.** Until OPEN turns them on, every card in a live app says "Rating not available". Your developer can build and test yours today.

If you show the number yourself, put the label "Pilot rating" and the reliability next to it. Never present it as an official OPEN rating. [What you may show players](index.md#what-you-may-show-players) has the full rules.

## What happens next

Clubs, leagues, and apps are welcome to ask to join the pilot. OPEN's [moderators](glossary.md#moderator), the volunteers who look after the network, review each request, because ratings are only as good as the matches behind them. The [pilot notice](https://github.com/openpickleball/.github/blob/main/PILOT.md) says more about the pilot and your data.

**If you run a club or a league:**

1. Email `info@openpb.org` and say that you would like to join the pilot.
2. Ask your players to sign up, and share the pilot notice's [sign-up note](https://github.com/openpickleball/.github/blob/main/PILOT.md#sign-up-note-for-leagues-and-partners) with them. It says what happens to their data.
3. [Set up your organizer](match-results-csv.md#before-you-start). One of the steps asks OPEN to verify it. Your email does not replace that step. You can do all of this now.
4. When [the pilot](index.md#the-pilot) opens, upload your results. At first, each match waits until a player on each team confirms it or a moderator [releases](glossary.md#release-a-match) it. A match that nobody confirms within 30 days does not count.

**If you have an app:**

1. Send your developer [the note below](#a-note-for-your-developer). They can build and test on their own computer now, with no approval.
2. Your developer registers your app and asks for approval, as [Getting approved](getting-approved.md) says. The OPEN account that registers the app owns it, and OPEN sends its emails there. So decide first who registers it, and never share an account's password. This request is how an app asks to join the pilot. For a rating card, they also ask for Log in with OPEN.
3. Once your app is approved, it can read ratings. It can send real results when [the pilot](index.md#the-pilot) has opened. Its rating cards show ratings when OPEN turns cards on.

If you have a question, or no developer yet, email `info@openpb.org`. Never put a password or a player's details in an email.

## Questions and answers

### What does it cost?

Nothing. Joining, sending matches, and reading ratings are free, and OPEN's [mission charter](https://github.com/openpickleball/.github/blob/main/CHARTER.md) rules out paid tiers.

### Can we use other rating systems too?

Yes. OPEN does not ask to be your only one.

### Can we send last season's results?

No. OPEN takes a match only within 30 days of the day it was played. Do not save up results while you wait for the pilot to open.

### What if a result is wrong?

A player in the match can dispute it, and it does not count while they do. A new organizer can do little about it alone. You cannot correct a match at first. You can only [void the whole upload](match-results-csv.md#void-a-file), which takes back the matches in it that still wait for their players, and then upload a fixed file, if its matches are still within 30 days. So check the results before you upload them. [How OPEN treats submitted matches](submitted-matches.md) says more.

### What does OPEN tell apps about our players?

An app that OPEN has approved can read a player's OPEN Code, their ratings and rating history, and a link to their OPEN profile. This includes players aged 13 to 17. OPEN never gives an app a player's name, email address, or city. It gives their age and gender division only if the player allows it. [Scopes and data shared](scopes.md) has the full list.

### Where do players see their rating?

In the [OPEN app](https://app.openpb.org/), after they sign in. Your club or league needs no website or app of its own.

## A note for your developer

Copy this into an email or a message:

> We are looking at OPEN, a free, open-source pickleball rating network. Its ratings are pilot ratings for now: they are unofficial and can change. Could you look at these pages and tell us how much work it would be for us?
>
<!-- guides:start -->
> - Quick start, about 15 minutes on your own computer: [partner.openpb.org/guides/quick-start](guides/quick-start.md)
> - Sandbox, a practice copy of OPEN with made-up players: [partner.openpb.org/guides/sandbox](guides/sandbox.md)
<!-- guides:end -->
> - Going live, and what OPEN checks: [partner.openpb.org/getting-approved](getting-approved.md)
> - Everything else: [partner.openpb.org](index.md)
>
> You need no approval to build and test. To show ratings, OPEN recommends its rating card, on a player's profile, once the player has connected their OPEN account. Cards are off in live apps for now. Do not send real match results until the pilot opens.
