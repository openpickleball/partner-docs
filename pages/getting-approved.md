---
description: How an application goes from the local sandbox to production, what OPEN's reviewers check, who approves it, and what can end the approval.
---

# Getting approved

OPEN's [moderators](glossary.md#moderator) approve every application by hand before it can use the [production](glossary.md#production) [API](glossary.md#api). Approval is free. This page says what they check and what happens after. For what you, your players, and your organizers get, read [Why partner with OPEN](index.md#why-partner-with-open).

This page is for apps and platforms that connect to OPEN's API. If you are an organizer and only [upload a CSV file of results](match-results-csv.md), you can skip it: you need no partner application, only an [Organizer](glossary.md#organizer) that OPEN has verified.

If you want help with registering, or have no developer yet, email `info@openpb.org`. Never email a [client secret](glossary.md#client-id-and-client-secret), an [access token](glossary.md#access-token), or a real player's details. [Support and status](support.md#what-to-put-in-a-report) has the full list. Do not send a security problem there: [report it privately](security.md#report-a-vulnerability) instead.

Build and test first. You do not need approval, or an OPEN account, to run the [sandbox](glossary.md#sandbox) on your own machine.

## The steps

1. **Build against the sandbox.** It is the OPEN backend on your machine, with made-up players.
2. **Create an OPEN account** and verify its email address.
3. **Turn on [two-factor authentication](glossary.md#two-factor-sign-in)** for your account. You need it to ask for production access, and to register an application for an Organizer, which also needs a recent two-factor step.
4. **Register your application.** You get a `client_id` and a client secret. The secret is shown once, so store it then.
5. **Ask for production access.**
6. **Wait for the review.** OPEN emails the account that owns the application when it is approved.
7. **Get access to Organizers**, if you submit matches. An Organizer's admin grants your application, using your `client_id`. An Organizer that owns your application does not need to grant it.

The drawing shows the same steps. If your application is not approved, OPEN does not email you yet: [After the decision](#after-the-decision) says how to find out, and how to ask again. Once it is approved, wait for [the pilot](index.md#the-pilot) to open before you send match results.

![From sandbox to production, in seven steps: build in the sandbox, create an account, turn on two-factor authentication, register, ask for production access, wait for the review, and get access to Organizers.](images/sandbox-to-production.svg){ width="440" height="1320" }

The OPEN app has no screen for registration or for the production request. You make both requests through the API.

<!-- guides:start -->
The integration guide has the requests for each step: [registering](guides/integration.md#9-register-your-application), [asking for production access](guides/integration.md#10-ask-for-production-access), and [getting access to Organizers](guides/integration.md#11-get-access-to-organizers-and-their-players).
<!-- guides:end -->

### There is no hosted sandbox

The sandbox runs only on your own machine. Its credentials never work in production, and your production credentials never work in the sandbox. A new application gets no token anywhere until it is approved.

## What to have ready

- A name for the application.
- The Organizer that owns it, if one does. It must already be verified when you register, and you must be one of its admins. This decides [who approves](#who-approves) your application. Leave it out for a platform.
- Its purpose: what it does with OPEN data or which matches it sends. Moderators read this.
- The [Scope Set](scopes.md#scope-sets) it needs: `read_only` to show ratings, `results_only` to send matches and nothing more, or `submitter` for both.
- A security contact: an email address where OPEN can write about a security problem. Use a shared mailbox that more than one person reads.
- [Redirect URIs](glossary.md#redirect-uri), if you will use [Log in with OPEN](glossary.md#log-in-with-open). Each must use https.
- The websites that will show OPEN's [rating cards](glossary.md#rating-card), if any, as `card_origins`: at most 10 exact https [origins](glossary.md#origin), such as `https://www.example.org`, with no path. In production, every card says "Rating not available" until OPEN turns rating cards on.
- Your agreement to the [sharing rules](scopes.md#what-open-never-shares).

Check these before you register. Later, the API lets you change only `card_origins`, with `PUT /api/v1/me/partner-applications/{client_id}/card-origins`, and ask for a wider Scope Set. A change to `card_origins` needs two-factor authentication and no review.

## What reviewers check

- The application has a purpose and a security contact.
- You accepted the sharing rules.
- Every redirect URI uses https.
- The owner's account is active and has two-factor authentication.
- If an Organizer owns the application, that Organizer is verified and you are still one of its admins.

Reviewers grant the Scope Set you asked for, or a narrower one. Ask only for what you need.

## Who approves

| Your application | Approved by |
| --- | --- |
| Owned by a verified Organizer | One moderator |
| A platform, owned by no Organizer | Two different moderators |

A moderator cannot review an application they own, or one owned by an Organizer they are a member of.

The reviewers are volunteers. During [the pilot](index.md#the-pilot) we expect to review a request within a few days. That is an estimate, not a promise.

## Approvals you ask for separately

Production approval does not include these. Each needs production approval first.

- **Log in with OPEN**, so players can link their account. OPEN's rating card needs it too, because a card shows a rating only for a player who linked your application. One moderator approves it for an application an Organizer owns, and two for a platform.
- **Submitting matches with no [Event](glossary.md#event).** Two different moderators approve it for every application. Once it is approved, your application starts in a [new application review period](glossary.md#review-period), when its matches wait for the players. The [submission format](submission-format.md#matches-with-no-event) calls it the trial period, and says what it allows and how it ends.

The API has no operation to ask for either one yet. Give your `client_id` when you ask, and never post or email your client secret:

- For Log in with OPEN, ask in [GitHub Discussions](https://github.com/openpickleball/.github/discussions).
- To submit matches with no Event, open an issue in the [partner docs repository](https://github.com/openpickleball/partner-docs/issues). Say what your application does and which kinds of matches it would send.

If you have no GitHub account, email `info@openpb.org` for either one, with the same details.

## After the decision

- **Approved.** You get an email, and your application can get tokens at once. Wait for [the pilot](index.md#the-pilot) to open before you send match results.
- **Not approved.** The moderator records a reason. OPEN does not email you about it yet, and the API does not show the reason. Read your application with `GET /api/v1/me/partner-applications/{client_id}`: if `approved` is false and `production_requested_at` is null again, the request was closed. Ask about the reason in GitHub Discussions, or email `info@openpb.org`. You can fix the problem and ask for production access again.
- **A wider Scope Set later.** Moving from `read_only` or `results_only` to `submitter` goes back to review. You cannot move between `read_only` and `results_only` directly: ask for `submitter`, and moderators can narrow it after they approve it. Your application keeps its current Scope Set while you wait.

## Suspension and revocation

A moderator can stop an application that is misused, or whose secret leaked.

- **Suspension** can be undone.
- **Revocation** is permanent. You would have to register a new application.

Both end every token of the application at once, players' tokens included, and block new ones. [Confirmed](glossary.md#confirmed) matches stay in OPEN. A revocation also [voids](glossary.md#void) your matches with no Event that still wait for the players.
