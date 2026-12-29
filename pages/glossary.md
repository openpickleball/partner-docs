---
description: What the words on this site mean, in one or two plain sentences each, for clubs, leagues, and developers who are new to OPEN.
---

# Glossary

What the words on this site mean. If you are new to OPEN, read [Start here](start-here.md) first.

## Access token

A temporary pass that software sends with its requests to OPEN's API. It lasts one hour.

## Agent skill

Instructions that teach an AI coding assistant one job, such as sending matches to OPEN.

## API

The way software talks to OPEN, for example to read ratings or send matches. You do not need it to upload a CSV file.

## API key

A secret code that some services give to software. OPEN does not use one: an application has a [client ID and client secret](#client-id-and-client-secret) instead.

## Application

Software that is registered with OPEN to use the API. This site also says "partner application" and "app".

## Client ID and client secret

An application's name and password for the API. You can share the client ID (`client_id`), but never the client secret.

## Client library

Ready-made code that a developer adds to an app, so that they write less of their own to use the API.

## Club

A place or group where people play. On OPEN, a club does not send results: it allows an [organizer](#organizer) to run events for it.

## Confirmed

A confirmed match is one that players on both teams agree with, or that OPEN trusts. When a match that an organizer or an application sent waits for its players, OPEN normally emails each of them a link to it. A match that waits for a player's team is also in that player's matches in the OPEN app, marked **Needs your confirmation**. See [Who confirms a match](submitted-matches.md#who-confirms-a-match).

## CSV file

A spreadsheet saved as plain text. OPEN's has [one row for each match](match-results-csv.md).

## Dispute

A player's statement that a match they are in is wrong. The match does not count until the dispute ends. See [Disputes](submitted-matches.md#disputes).

## Endpoint

One address in the API, for one kind of request. The token endpoint is the one that gives out access tokens.

## Event

A tournament, a league, or other organized play, with a start date and an end date. An organizer creates it on OPEN and sends its matches under it.

## Held

A held match may be a copy of another one. It does not count until that question is settled. See [Duplicates](submitted-matches.md#duplicates).

## Log in with OPEN

The way a player connects their OPEN account to an app. The player signs in to OPEN and agrees, and the app never sees their password.

## Moderator

One of the volunteers who look after the network. Moderators review organizers and applications.

## OAuth

The common standard behind Log in with OPEN and access tokens.

## OPEN Code

The ID that OPEN gives to each player, organizer, club, Event, and match. The first letter says which: `P` is a player, `G` an organizer, `C` a club, `E` an Event, and `M` a match. The CSV page's "OPEN player ID" is the player's OPEN Code, such as `P-7K3M-QX9H`.

## OpenAPI document

A file that lists every request an API takes and every answer it gives, in a form that tools can read.

## Organizer

The league, club, or group that runs events and sends their results. One person can be an organizer too. An organizer and a [club](#club) are separate on OPEN: the club allows the organizer to run events for it, and then OPEN can verify the organizer. If you run both, you create both. See [Before you start](match-results-csv.md#before-you-start).

## Origin

The start of a website's address, with no page after it, such as `https://www.example.org`.

## Payload

The data inside a request, such as the players and scores of one match.

## Pending

A pending match is on record and waits for its players to confirm it. It does not count yet.

## Pilot

The first time that leagues and partner apps send real match results to OPEN. No official OPEN rating is live. Pilot ratings are unofficial and can change. Confirmed matches sent during the pilot carry over and count toward official ratings. Sandbox matches never do. See [The pilot](index.md#the-pilot).

## Production

The real OPEN, with real players and matches. The [sandbox](#sandbox) is the practice copy.

## Rating

A number that says how well somebody plays. OPEN works it out from the results of their matches.

## Rating card

A small panel that OPEN provides for web pages. It shows a player's rating, its label, and its reliability. See [What you may show players](index.md#what-you-may-show-players).

## Rating spec

The published document that says how OPEN works out ratings.

## Redirect URI

The address in your app that a player comes back to after Log in with OPEN.

## Release a match

When a moderator releases a match that waits for its players, the match is confirmed without them. Only OPEN decides when to do this, so still ask your players to confirm.

## Reliability

How sure OPEN is of a rating.

## Replay

Working out the ratings again from every match that counts, for example after a match is corrected. A player's rating can change this way when they have not played.

## Review period

The time after OPEN verifies an organizer, or approves an application to send matches with no Event. In that time, the organizer's matches, or the application's matches with no Event, wait for the players to confirm them. The OPEN app calls it a trial, and the API calls it a trial period. It is neither [the pilot](#pilot) nor the moderators' review of a request. See [Who confirms a match](submitted-matches.md#who-confirms-a-match).

## Sandbox

A practice copy of OPEN, with made-up players, that a developer runs on their own computer.

## Schema

The list of fields in one kind of request or answer, and what each may hold.

## Scope and Scope Set

A scope is one thing an application may do, such as read ratings. A Scope Set is the group of scopes that OPEN approved it for. See [The scopes](scopes.md#the-scopes).

## Two-factor sign-in

Signing in with your password and a second proof, such as a code from an app on your phone. It is also called two-factor authentication.

## UTC

The world's standard time. OPEN counts days in UTC, so its day can end some hours before or after yours.

## UTF-8

The usual way to save text so that every letter reads correctly, accents included. [Quick start](match-results-csv.md#quick-start) on the CSV page says how to choose it.

## Void

To void a match is to cancel it. It stays on record and does not count. To take back a dispute is to [withdraw](#withdraw) it.

## Vouch

To tell OPEN that a [held](#held) match is a separate match, not a repeat of another one. A vouch cannot be undone.

## Webhook

A message that OPEN sends to an app's server when something changes, so the app does not have to keep asking.

## Withdraw

A player withdraws their own dispute when they no longer say that the match is wrong. This does not [void](#void) the match.
