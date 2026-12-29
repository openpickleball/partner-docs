---
description: Install the OPEN match submission skill, so an AI coding assistant builds an integration in the integration guide's order and keeps its rules.
---

# Agent skill for match submission

Many platforms build their integration with an AI coding assistant. The OPEN match submission skill gives the assistant the [integration guide](integration.md)'s path in the right order, and the rules a platform must never break. It is a folder in the open [Agent Skills](https://agentskills.io/specification) format: `SKILL.md` and two reference files.

!!! warning "Pilot ratings only"

    No official OPEN rating is live. Pilot ratings are unofficial and can change. Confirmed matches sent during the pilot carry over and count toward official ratings. Sandbox matches never do. The skill tells the assistant never to present a pilot rating as an official OPEN rating. [What the pilot means](../index.md#the-pilot) says more.

## What it covers

In order: registering and approval, the client credentials token and scopes, mapping platform player IDs, checking a batch, submitting single and bulk matches, reading statuses again, corrections and voids, and the [sandbox](sandbox.md). It states these rules plainly:

- Show the label "Pilot rating" and the rating's reliability next to it, wherever a rating is shown.
- Give each match one `external_id`, and use the same one for every retry.
- Never resend a failed match's `external_id` unchanged.
- A bulk check result is advisory.
- OPEN does not store a failed match, so the platform keeps its reasons.
- On a 429, wait `Retry-After` once, and never retry in a loop.
- Never send player names. Name players by OPEN Code or mapped platform player ID only.

It links the [example league integration](https://github.com/openpickleball/partner-docs/tree/main/examples/league-python) as the reference implementation of these rules. Its reference files hold the error codes an integration meets most and the field mapping table.

## Version

The skill's front matter names its version (`metadata.version`) and the API release it was checked against (`metadata.api-release`). CI checks every request and payload in it against that release's verified OpenAPI document, its field mapping against the release's match schema, and its error codes against the [error codes](../error-codes.md) page. When the guide's steps or rules change, the skill changes in the same pull request, with a new version.

## Install it

Get the folder from the [partner-docs repository](https://github.com/openpickleball/partner-docs/tree/main/skills/open-match-submission):

```bash
git clone --depth 1 https://github.com/openpickleball/partner-docs.git
```

Then copy `partner-docs/skills/open-match-submission` into the folder your assistant reads skills from. Keep the folder's name: it must match the skill's `name`. A folder in your project applies to that project only. A folder in your home directory applies to every project.

| Assistant | In your project | For all your projects |
| --- | --- | --- |
| Claude Code | `.claude/skills/` | `~/.claude/skills/` |
| OpenAI Codex | `.agents/skills/` | `~/.agents/skills/` |
| GitHub Copilot in VS Code | `.github/skills/` | `~/.copilot/skills/` |

For example, for Claude Code in every project:

```bash
mkdir -p ~/.claude/skills && cp -R partner-docs/skills/open-match-submission ~/.claude/skills/
```

Another assistant that reads Agent Skills takes the same folder: put it where that assistant looks for skills. Folder locations change between releases of an assistant, so check its own docs if the skill does not load.

## Use it

Start the [sandbox](sandbox.md) and keep its values in your environment, then ask the assistant for the integration, such as "Send our league's results to OPEN with the bulk check, and read their statuses again". The skill works against the sandbox first. Production needs your application registered and approved, as the [integration guide](integration.md#9-register-your-application) explains.

Review what the assistant writes as you would any other code. The skill holds placeholder credentials and made-up players only. Never paste a real client secret into a prompt.

## License

The skill is licensed under Apache-2.0, like the request collection and the example. Its source is [`skills/open-match-submission`](https://github.com/openpickleball/partner-docs/tree/main/skills/open-match-submission).
