---
description: A plain introduction for club owners, league organizers, and founders. What OPEN and its pilot are, which way of working with OPEN fits you, what you need, and what to do next.
---

# Start here

This page is for people who run a club, a league, or an app that players use. You need no technical background to read it.

## What OPEN is

OPEN, the Open Pickleball Evaluation Network, is a free pickleball rating network run by volunteers. A rating is a number that says how well somebody plays. OPEN works it out from the results of their matches. Next to each rating, OPEN shows its **reliability**: how sure OPEN is of that number.

No company owns OPEN, and its code and its rating method are public.

**What it is not yet:** OPEN is in early development, and it has no official ratings yet. The ratings you can see today are pilot ratings.

## What the pilot means

The pilot is the first time that leagues and partner apps send real match results to OPEN. [Home](index.md#the-pilot) says when it opens.

!!! warning "Pilot ratings only"

    No official OPEN rating is live. Pilot ratings are unofficial and can change. Confirmed matches sent during the pilot carry over and count toward official ratings. Sandbox matches never do.

In other words:

- **Your matches count later.** A match you send during the pilot also counts toward official ratings once those start, as long as it is confirmed. Confirmed means that a source OPEN trusts, or players on both teams, stand behind the result.
- **The ratings can change.** Please do not use a pilot rating to decide who can enter an event.
- **Practice matches never count.** The sandbox is a practice copy of OPEN, with made-up players, that a developer runs on their own computer.
- **Results stay on record.** A wrong match can be corrected or withdrawn, but OPEN keeps the record of it.

## Choose an option

| Option | Choose it if | Who does the work |
| --- | --- | --- |
| **Upload a CSV file** | You run a club or a league, and you have your results in a spreadsheet. A CSV file is a spreadsheet saved as plain text. | You. No developer needed. |
| **Show a rating card** | You have an app or a website where players have a profile, and you want to show their rating there. | A web developer |
| **Read ratings** | You want the rating numbers inside your own screens. | A developer |
| **Send matches from your software** | Your software already holds the results, and you want it to send them to OPEN by itself. | A developer. This is the most work. |

You can use more than one. If you have no developer, upload a CSV file.

## What you need first

**For every option, each player needs their own OPEN account.** OPEN cannot take a match when one of its players has none, and it has no rating for somebody without an account. Players [sign up](https://app.openpb.org/account/signup) for free and must be 13 or older. Each player then has an OPEN Code, such as `P-7K3M-QX9H`, which tells OPEN who played.

**To upload a CSV file,** you also need an organizer that OPEN has verified. An organizer is the league, club, or group that runs the events. You create it in the OPEN app, and [Before you start](match-results-csv.md#before-you-start) has each step.

**For the other three options,** you also need a developer, and OPEN's approval for your app. [Getting approved](getting-approved.md) is written for your developer. To send matches, you also need permission from each organizer whose results you send.

## Show ratings in your app

We recommend OPEN's rating card, on a player's profile in your app. The card is a small panel that OPEN provides. It always shows the current rating, with the label "Pilot rating" and the reliability.

A player's card appears once the player has signed in with OPEN from your app and connected their OPEN account to it. OPEN calls this Log in with OPEN. Until then, show no card, and offer the player a way to connect.

**Rating cards are off for now.** Until OPEN turns them on, every card in a live app says "Rating not available". Your developer can build and test yours today.

If you show the number yourself, put the label "Pilot rating" and the reliability next to it. Never present it as an official OPEN rating. [What you may show players](index.md#what-you-may-show-players) has the full rules.

## What happens next

Clubs, leagues, and apps are welcome to ask to join the pilot. OPEN's moderators, the volunteers who look after the network, review each request, because ratings are only as good as the matches behind them. The [pilot notice](https://github.com/openpickleball/.github/blob/main/PILOT.md) says more about the pilot and your data.

**If you run a club or a league:**

1. Email `info@openpb.org` and say that you would like to join the pilot.
2. Ask your players to sign up, and [set up your organizer](match-results-csv.md#before-you-start). You can do both now.
3. When [the pilot](index.md#the-pilot) opens, upload your results. At first, each match waits until a player on each team confirms it or a moderator releases it.

**If you have an app:**

1. Send your developer [the note below](#a-note-for-your-developer). They can build and test now, with no approval.
2. Your developer registers your app and asks for approval, as [Getting approved](getting-approved.md) says.
3. When your app is approved and [the pilot](index.md#the-pilot) has opened, your app can send real results.

If you have a question, or no developer yet, email `info@openpb.org`. Never put a password or a player's details in an email.

## Questions and answers

### What does it cost?

Nothing. Joining, sending matches, and reading ratings are free, and OPEN's [mission charter](https://github.com/openpickleball/.github/blob/main/CHARTER.md) rules out paid tiers.

### Can we use other rating systems too?

Yes. OPEN does not ask to be your only one.

### Can we send last season's results?

No. OPEN takes a match only within 30 days of the day it was played. Do not save up results while you wait for the pilot to open.

### What if a result is wrong?

You can correct or withdraw it, and a player in the match can dispute it. A match does not count while it is disputed. [How OPEN treats submitted matches](submitted-matches.md) says more.

### What does OPEN tell apps about our players?

Never a name, an email address, or a city. An app gets a player's age and gender division only if that player allows it. [Scopes and data shared](scopes.md#what-open-never-shares) has the full list.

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
