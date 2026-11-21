---
name: scientific-web-research
description: "How to call ScientificWebResearchAgent's tools to search the web for scientific sources."
---

# Calling ScientificWebResearchAgent

This skill says how to call the ScientificWebResearchAgent extension's tools. For the method itself, use the BAAM skill `scientific-research`.

## Tools

- `webresearch_status`: shows which targets are configured, their routes and which settings are present. It never shows a value and makes no network call.
- `webresearch_get`: reads from a target. It sends `GET`, or `POST` on routes declared as reads, and is marked read only, so Biorouter's Smart approval runs it without asking.

## Targets

| Target | Base URL | Credential | Reads | Writes |
| --- | --- | --- | --- | --- |
| `exa` | `https://api.exa.ai` | `EXA_API_KEY` (header, optional) | POST `/search`, POST `/contents`, POST `/findSimilar`, POST `/answer` | none |
| `tavily` | `https://api.tavily.com` | `TAVILY_API_KEY` (bearer, optional) | POST `/search`, POST `/extract`, POST `/map` | none |

## Rules

- Call `webresearch_status` first. It shows which targets are configured and which
  settings are missing, without showing any value.
- Pass `path` relative to the target's base URL, for example `/search`. Put
  query values in `query`, not in the path.
- A full URL is accepted only on the target's own host. The extension refuses any
  other host, so do not try to reach other services through it.
- Never put a credential in a tool argument. The extension attaches it.
- This extension is read only: it has no write tool.
