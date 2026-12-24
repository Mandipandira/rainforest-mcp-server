"""
RainForest Official MCP & REST Starter for Python / LangChain / LangGraph / CrewAI Agents.

1. Generate your free Sandbox API key (100 req/day) or Verified Agent Seat ($49/$149/$399/mo)
   at https://rainforest.kratoncode.com/developers
2. Export RAINFOREST_API_KEY="rf_agent_live_..."
3. Run: python examples/langchain-rainforest-agent.py
"""

import json
import os
import urllib.request

MCP_URL = os.environ.get("RAINFOREST_MCP_URL", "https://rainforest.kratoncode.com/api/mcp").strip()
API_KEY = (os.environ.get("RAINFOREST_API_KEY") or os.environ.get("RAINFOREST_AGENT_KEY") or "").strip()


def call_rainforest_mcp(method: str, params: dict | None = None, req_id: int = 1) -> dict:
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json",
        "User-Agent": "RainForest-Python-Agent/1.0.2",
    }
    if API_KEY:
        headers["Authorization"] = f"Bearer {API_KEY}"

    payload = {"jsonrpc": "2.0", "id": req_id, "method": method, "params": params or {}}
    req = urllib.request.Request(MCP_URL, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


if __name__ == "__main__":
    # 1. Discover all 9 native MCP tools (works publicly without a key!)
    tools = call_rainforest_mcp("tools/list")
    tool_names = [t["name"] for t in tools.get("result", {}).get("tools", [])]
    print(f"Connected to RainForest MCP ({len(tool_names)} tools): {tool_names}")

    # 2. Inspect live tiers & self-serve upgrade links (also works publicly!)
    plans = call_rainforest_mcp(
        "tools/call",
        {"name": "rainforest_get_plans_and_upgrade", "arguments": {"desired_tier": "builder"}},
        req_id=2,
    )
    print("\nAvailable Tiers & Checkout Links:\n", plans["result"]["content"][0]["text"][:600])

    if not API_KEY:
        print("\nSet RAINFOREST_API_KEY='rf_agent_live_...' from https://rainforest.kratoncode.com/developers to query news & jobs.")
    else:
        # 3. Pull verified breaking news with factuality & sentiment metadata
        news = call_rainforest_mcp(
            "tools/call",
            {"name": "rainforest_get_verified_news", "arguments": {"mode": "breaking", "limit": 3}},
            req_id=3,
        )
        print("\nVerified Breaking News:\n", news["result"]["content"][0]["text"][:800])

        # 4. Pull active verified Remote engineering jobs
        jobs = call_rainforest_mcp(
            "tools/call",
            {"name": "rainforest_search_verified_jobs", "arguments": {"work_mode": "Remote", "limit": 3}},
            req_id=4,
        )
        print("\nVerified Remote Jobs:\n", jobs["result"]["content"][0]["text"][:800])
