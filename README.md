# Scientific Web Research

A Biorouter extension for scientific web search (Exa and Tavily).

Search the web for scientific sources with Exa and Tavily, with typed search tools. Each key goes only to its own service.

Current version: **0.2.3**

Scientific Web Research is a `.brxt` bundle built on the BRXT adapter kit 1.1.0.
Install it from BAAM in Biorouter, or download the bundle from the
[releases of biorouter-scientific-web-research](https://github.com/BaranziniLab/biorouter-scientific-web-research/releases)
and install it from the file:

```bash
biorouter extension install scientificwebresearchagent.brxt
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

## Provenance and credits

<!-- Generated from provenance.json by the Biorouter BRXT adapter kit. Do not edit by hand: scripts/build_brxt.py refuses a section that differs (PV17). -->

Made by the Baranzini Lab (Wanjun Gu, UCSF).

Original work of the Baranzini Lab.

### Sources

| Source | Version or commit | Licence | Credit and people | Use and what |
| --- | --- | --- | --- | --- |
| [FastMCP](https://github.com/PrefectHQ/fastmcp) | version 4.2.3 | Apache-2.0 | Jeremiah Lowin, Nate Nowack and Prefect | installed as a dependency: Python dependency (fastmcp\>=4.0,\<5, locked at 4.2.3): the MCP server framework the vendored adapter kit runs on |
| [HTTPX](https://github.com/encode/httpx) | version 0.28.1 | BSD-3-Clause | Encode OSS Ltd | installed as a dependency: Python dependency (httpx\>=0.28.1,\<1, locked at 0.28.1): the HTTP client the vendored adapter kit sends every request with |
| [Pydantic](https://github.com/pydantic/pydantic) | version 2.13.4 | MIT | Pydantic Services Inc. and individual contributors | installed as a dependency: Python dependency (pydantic\>=2.11.7,\<3, locked at 2.13.4): the vendored adapter kit declares its tool arguments with pydantic fields |
| [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk) | version 2.3.0 | MIT | Anthropic, PBC | installed as a dependency: Python dependency: the MCP types (mcp.types) the kit's tools return and annotate; FastMCP installs it |

### Data and services

| Data or service | Kind | Provider | Terms | How it is used | Citation |
| --- | --- | --- | --- | --- | --- |
| [Exa API (api.exa.ai)](https://api.exa.ai) | service | Exa Labs, Inc. | Used with the person's own Exa account and API key, under the Terms of Service of Exa Labs, Inc., which govern access to and use of its API (https://exa.ai/assets/Exa_Labs_Terms_of_Service.pdf, read 2026-11-29) | read at run time |  |
| [Tavily API (api.tavily.com)](https://api.tavily.com) | service | Tavily (AlphaAI Technologies Inc.) | Used with the person's own Tavily account and API key, under the Tavily Platform Terms of Service of AlphaAI Technologies Inc., doing business as Tavily (https://www.tavily.com/terms, last updated 2026-05-04, read 2026-11-29) | read at run time |  |

### Contributors

- Wanjun Gu, Baranzini Lab, UCSF: author

The copyright lines and licences of the components above are in `NOTICE`.

Curated and organized by Wanjun Gu, Baranzini Lab, UCSF.

## License

Apache-2.0. See `LICENSE` and `NOTICE`.
