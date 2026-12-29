---
description: Install OPEN's agent skills, so an AI coding assistant sends matches, shows ratings and rating cards, or links accounts and receives webhooks, and keeps the rules.
---

# Agent skills

Many platforms build their integration with an AI coding assistant. OPEN's agent skills give the assistant the steps of these guides in the right order, and the rules a platform must never break. Each skill is a folder in the open [Agent Skills](https://agentskills.io/specification) format: `SKILL.md` and its reference files.

!!! warning "Pilot ratings only"

    No official OPEN rating is live. Pilot ratings are unofficial and can change. Confirmed matches sent during the pilot carry over and count toward official ratings. Sandbox matches never do. The skills tell the assistant never to present a pilot rating as an official OPEN rating. [What the pilot means](../index.md#the-pilot) says more.

## Choose a skill

| Skill | What it teaches | Choose it to |
| --- | --- | --- |
| [`open-match-submission`](https://github.com/openpickleball/partner-docs/tree/main/skills/open-match-submission) | Mapping your players, checking a batch, sending matches, reading their statuses again, corrections, and voids | Send match results to OPEN |
| [`open-ratings-and-cards`](https://github.com/openpickleball/partner-docs/tree/main/skills/open-ratings-and-cards) | Reading ratings and peak ratings, showing them with their label and reliability, and the rating card on a web page | Show OPEN ratings |
| [`open-linking-and-webhooks`](https://github.com/openpickleball/partner-docs/tree/main/skills/open-linking-and-webhooks) | Log in with OPEN, refreshing tokens, unlinking, and receiving signed webhooks | Let players connect their OPEN account, or hear about changes |

Each skill works on its own, and starts with the [sandbox](sandbox.md). Install the ones your platform needs. A rating card shows a rating only for a player who connected, so a website with cards usually needs the last two.

## The rules they state

Every skill:

- Show the label "Pilot rating" and the rating's reliability next to it, wherever a rating is shown.
- On a 429, wait `Retry-After` once, and never retry in a loop.
- Keep the client secret and every token on your server.

Match submission:

- Give each match one `external_id`, and use the same one for every retry. Never resend a failed match unchanged.
- A bulk check result is advisory, and OPEN does not store a failed match, so the platform keeps its reasons.
- Never send player names. Name players by OPEN Code or mapped platform player ID only.

Ratings and cards:

- Show no card before the player has connected. Offer them a way to connect.

Linking and webhooks:

- Make a new code verifier and `state` for each sign-in, and check `state` and `iss` on the way back.
- Store each new refresh token before you use the new access token, and never send an old one.
- Check a webhook's signature over the raw bytes before you read the event.

The match submission skill links the [example league integration](https://github.com/openpickleball/partner-docs/tree/main/examples/league-python) as the reference implementation of its rules.

## Version

Each skill's front matter names its version (`metadata.version`) and the API release it was checked against (`metadata.api-release`). CI checks every request and answer in the skills against that release's verified OpenAPI document, and their error codes against the [error codes](../error-codes.md) page. It also checks the match skill's field mapping, and the linking skill's code challenge and webhook signature. When a guide's steps or rules change, the skill changes in the same pull request, with a new version.

## Install them

Get the folders from the [partner-docs repository](https://github.com/openpickleball/partner-docs/tree/main/skills):

```bash
git clone --depth 1 https://github.com/openpickleball/partner-docs.git
```

Then copy each folder you want from `partner-docs/skills/` into the folder your assistant reads skills from. Keep the folder's name: it must match the skill's `name`. A folder in your project applies to that project only. A folder in your home directory applies to every project.

| Assistant | In your project | For all your projects |
| --- | --- | --- |
| Claude Code | `.claude/skills/` | `~/.claude/skills/` |
| OpenAI Codex | `.agents/skills/` | `~/.agents/skills/` |
| GitHub Copilot in VS Code | `.github/skills/` | `~/.copilot/skills/` |

For example, for all three skills, for Claude Code in every project:

```bash
mkdir -p ~/.claude/skills && cp -R partner-docs/skills/open-* ~/.claude/skills/
```

Another assistant that reads Agent Skills takes the same folders: put them where that assistant looks for skills. Folder locations change between releases of an assistant, so check its own docs if a skill does not load.

## Use them

Start the [sandbox](sandbox.md) and keep its values in your environment, then ask the assistant for the job, such as:

- "Send our league's results to OPEN with the bulk check, and read their statuses again."
- "Show each player's OPEN rating on their profile."
- "Let players connect their OPEN account, and update our copy when a rating changes."

The skills work against the sandbox first. Production needs your application registered and approved, as the [integration guide](integration.md#9-register-your-application) explains.

Review what the assistant writes as you would any other code. The skills hold placeholder credentials and made-up players only. Never paste a real client secret into a prompt.

## License

The skills are licensed under Apache-2.0, like the request collection and the example. Their source is [`skills/`](https://github.com/openpickleball/partner-docs/tree/main/skills).
