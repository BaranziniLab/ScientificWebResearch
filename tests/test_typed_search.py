"""The typed Exa and Tavily search tools send each key to its own service only."""

import asyncio
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from kit_testing import echo_server, leak_suite  # noqa: E402
from scientificwebresearchagent import server  # noqa: E402
from scientificwebresearchagent._kit import safe_http, spec as spec_mod  # noqa: E402

SPEC_DATA = json.loads((ROOT / "src" / "scientificwebresearchagent" / "adapter.json").read_text(encoding="utf-8"))
EXA, TAVILY = "exa-key-1234567890abcdef", "tavily-key-fedcba0987654321"


class TypedSearch(unittest.TestCase):
    def run_tools(self, calls):
        with tempfile.TemporaryDirectory() as tmp:
            fleet = echo_server.EchoFleet(Path(tmp), leak_suite.echo_server_names(SPEC_DATA), hosts=leak_suite.echo_hosts(SPEC_DATA))
            try:
                spec = spec_mod.load_adapter_spec(leak_suite.rewrite_spec_for_echo(SPEC_DATA, fleet))
                client = safe_http.SafeHttpClient(
                    spec.targets,
                    user_agent="test",
                    environ={"EXA_API_KEY": EXA, "TAVILY_API_KEY": TAVILY},
                    verify=fleet.ca.client_context(),
                    trust_env=False,
                )
                from scientificwebresearchagent._kit.tools import build_server

                mcp = build_server(spec, version="0.0.0", client=client)
                server.register_extra_tools(mcp, spec, client)

                async def go():
                    async with leak_suite.in_process_session(mcp) as session:
                        names = sorted(await session.list_tools())
                        results = [await session.call(name, args) for name, args in calls]
                        return names, results

                names, results = asyncio.run(go())
                return names, results, fleet.log.snapshot()
            finally:
                fleet.stop()

    def test_each_key_reaches_only_its_own_service(self):
        names, results, log = self.run_tools(
            [("exa_search", {"query": "crispr screens", "num_results": 3}), ("tavily_search", {"query": "crispr screens", "include_domains": ["nature.com"]})]
        )
        self.assertEqual(names, ["exa_search", "tavily_search", "webresearch_get", "webresearch_status"])
        self.assertFalse(any(r.is_error for r in results), [r.text for r in results])
        exa = [r for r in log if r.server == "t-exa"]
        tavily = [r for r in log if r.server == "t-tavily"]
        self.assertEqual([(r.method, r.path) for r in exa], [("POST", "/search")])
        self.assertEqual([(r.method, r.path) for r in tavily], [("POST", "/search")])
        self.assertEqual(exa[0].header("x-api-key"), EXA)
        self.assertEqual(tavily[0].header("authorization"), f"Bearer {TAVILY}")
        for request in exa:
            self.assertNotIn(TAVILY, request.raw_text())
        for request in tavily:
            self.assertNotIn(EXA, request.raw_text())
        self.assertEqual(json.loads(exa[0].body)["numResults"], 3)
        self.assertEqual(json.loads(tavily[0].body)["include_domains"], ["nature.com"])
        for result in results:
            self.assertNotIn(EXA, result.text)
            self.assertNotIn(TAVILY, result.text)

    def test_the_search_tools_are_read_only(self):
        from scientificwebresearchagent._kit.tools import build_server

        mcp = build_server(server.load_spec(), version="0.0.0")
        server.register_extra_tools(mcp, server.load_spec())

        async def go():
            async with leak_suite.in_process_session(mcp) as session:
                return await session.list_tools()

        tools = asyncio.run(go())
        for name in ("exa_search", "tavily_search"):
            self.assertTrue(tools[name]["annotations"].get("readOnlyHint"), name)


if __name__ == "__main__":
    unittest.main()
