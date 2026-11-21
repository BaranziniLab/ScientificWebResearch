# ScientificWebResearchAgent

Search the web for scientific sources with Exa and Tavily, with typed search tools. Each key goes only to its own service.

Current version: **0.2.0**

This is a Biorouter extension (a `.brxt` bundle) built on the BRXT adapter kit
1.0.0. Install it from BAAM in Biorouter, or from a file:

```bash
biorouter extension install dist/scientificwebresearchagent.brxt
```

## Tools

- `webresearch_status`: shows which targets are configured, their routes and which settings are present. It never shows a value and makes no network call.
- `webresearch_get`: reads from a target. It sends `GET`, or `POST` on routes declared as reads, and is marked read only, so Biorouter's Smart approval runs it without asking.

## Targets

| Target | Base URL | Credential | Reads | Writes |
| --- | --- | --- | --- | --- |
| `exa` | `https://api.exa.ai` | `EXA_API_KEY` (header, optional) | POST `/search`, POST `/contents`, POST `/findSimilar`, POST `/answer` | none |
| `tavily` | `https://api.tavily.com` | `TAVILY_API_KEY` (bearer, optional) | POST `/search`, POST `/extract`, POST `/map` | none |

## Settings

| Variable | Required | Secret | Purpose |
| --- | --- | --- | --- |
| `EXA_API_KEY` | no | yes | Exa API key, sent only to api.exa.ai |
| `TAVILY_API_KEY` | no | yes | Tavily API key, sent only to api.tavily.com |
| `SCIENTIFIC_WEB_RESEARCH_LOG_LEVEL` | no | no | Logging level |

## How it protects your credentials

- Each credential is attached only to requests for its own target's host. A full URL
  that names another host, a path starting with `//`, plain `http` and a redirect to
  another host are all refused, so a prompt that names a URL cannot move a key off
  the service it belongs to.
- Reads use `GET`, or `POST` on the routes declared as reads. Writes go through a
  separate tool that Biorouter asks you to approve every time, and only to declared
  routes.
- The extension never runs a local command. Use Biorouter's Developer shell for that.
- Credential values never appear in tool results, error messages or logs.

## Develop and release

```bash
uv sync
uv run python -m unittest discover -s tests -v   # contract tests and leak suite
uv run python scripts/build_brxt.py               # writes dist/scientificwebresearchagent.brxt and SHA256SUMS
uv run python scripts/version.py X.Y.Z            # moves every version string together
```

Push a tag `vX.Y.Z` equal to the manifest version to publish a release. The release
workflow refuses any other tag. Do not edit `src/scientificwebresearchagent/_kit/` or `tests/kit_testing/`:
they are vendored from the kit in the Biorouter repository
(`scripts/brxt-adapter-kit/`, documented in `docs/extensions/brxt-adapter-kit.md`).

## License

Apache-2.0. See `LICENSE` and `NOTICE`.
