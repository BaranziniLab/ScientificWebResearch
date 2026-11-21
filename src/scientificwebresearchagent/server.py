"""ScientificWebResearchAgent MCP server.

The service surface (targets, credentials, routes, instructions and any notice)
is declared in adapter.json. The HTTP rules live in the vendored kit under
_kit/; never edit those files here, change the kit and vendor it again.

Add typed tools for this service in register_extra_tools. A typed tool that
reaches the network uses the kit's SafeHttpClient, never httpx or requests
directly, and no tool runs a local command: the Developer shell is the one
command runner in Biorouter.
"""

import logging
import os
from importlib import resources
from typing import Literal, Optional

from fastmcp import FastMCP
from mcp.types import ToolAnnotations
from pydantic import Field

from scientificwebresearchagent import __version__
from scientificwebresearchagent._kit.spec import AdapterSpec, load_adapter_spec
from scientificwebresearchagent._kit.safe_http import SafeHttpClient
from scientificwebresearchagent._kit.tools import _call, build_server, user_agent

LOG_LEVEL_ENV = "SCIENTIFIC_WEB_RESEARCH_LOG_LEVEL"


def load_spec() -> AdapterSpec:
    text = resources.files("scientificwebresearchagent").joinpath("adapter.json").read_text(encoding="utf-8")
    return load_adapter_spec(text)


SEARCH_ANNOTATIONS = dict(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=True)


def register_extra_tools(mcp: FastMCP, spec: AdapterSpec, client: Optional[SafeHttpClient] = None) -> None:
    """Typed search tools. Each reaches only its own service, through the kit's client."""

    http = client or SafeHttpClient(spec.targets, user_agent=user_agent(spec, __version__))

    def exa_search(
        query: str = Field(description="What to search for. Natural language works best."),
        num_results: int = Field(default=5, ge=1, le=25, description="How many results to return."),
        max_characters: int = Field(default=1000, ge=0, le=10000, description="Characters of page text to return per result; 0 returns links only."),
        include_domains: Optional[list[str]] = Field(default=None, description="Only these domains."),
        exclude_domains: Optional[list[str]] = Field(default=None, description="Never these domains."),
    ):
        body: dict = {"query": query, "numResults": num_results}
        if max_characters:
            body["contents"] = {"text": {"maxCharacters": max_characters}}
        if include_domains:
            body["includeDomains"] = include_domains
        if exclude_domains:
            body["excludeDomains"] = exclude_domains
        return _call(http, lambda: http.read("exa", "/search", json_body=body))

    mcp.tool(
        exa_search,
        name="exa_search",
        description="Search the web with Exa and return titles, URLs and page text. Needs EXA_API_KEY, which is sent only to api.exa.ai.",
        annotations=ToolAnnotations(title="Exa web search", **SEARCH_ANNOTATIONS),
    )

    def tavily_search(
        query: str = Field(description="What to search for."),
        max_results: int = Field(default=5, ge=1, le=20, description="How many results to return."),
        search_depth: Literal["basic", "advanced"] = Field(default="basic", description="advanced is slower and uses more of the person's quota."),
        topic: Literal["general", "news"] = Field(default="general", description="Kind of search."),
        include_answer: bool = Field(default=False, description="Ask Tavily for a short generated answer."),
        include_domains: Optional[list[str]] = Field(default=None, description="Only these domains."),
        exclude_domains: Optional[list[str]] = Field(default=None, description="Never these domains."),
    ):
        body: dict = {"query": query, "max_results": max_results, "search_depth": search_depth, "topic": topic, "include_answer": include_answer}
        if include_domains:
            body["include_domains"] = include_domains
        if exclude_domains:
            body["exclude_domains"] = exclude_domains
        return _call(http, lambda: http.read("tavily", "/search", json_body=body))

    mcp.tool(
        tavily_search,
        name="tavily_search",
        description="Search the web with Tavily and return titles, URLs and content. Needs TAVILY_API_KEY, which is sent only to api.tavily.com.",
        annotations=ToolAnnotations(title="Tavily web search", **SEARCH_ANNOTATIONS),
    )


def create_server(client: Optional[SafeHttpClient] = None) -> FastMCP:
    spec = load_spec()
    mcp = build_server(spec, version=__version__, client=client)
    register_extra_tools(mcp, spec, client)
    return mcp


def main() -> None:
    level = os.getenv(LOG_LEVEL_ENV, "INFO").upper() if LOG_LEVEL_ENV else "INFO"
    logging.basicConfig(level=getattr(logging, level, logging.INFO))
    create_server().run(transport="stdio", show_banner=False)


if __name__ == "__main__":
    main()
