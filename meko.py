"""Meko client: real MCP over HTTPS when MEKO_API_KEY is set, an honest
local stand-in when it is not.

The stand-in exists so the demo never dies on stage and so anyone can
clone and run the repo in one command. It is labelled as local in the
UI and in every trace. The submission video must run against real Meko
datapacks; nothing here pretends otherwise.

Quota note (Meko Free tier, lifetime): 1,000 context searches, 1,000
memory searches, 1,000 knowledge searches, 10,000 memory adds. So the
agents make ONE context_search per decision, never a fan-out, and cache
policy knowledge at startup.
"""
from __future__ import annotations

import base64
import hashlib
import json
import os
import urllib.request


class LocalMeko:
    """Same surface as the MCP tools we use, backed by memory."""
    name = "local stand-in (set MEKO_API_KEY for real Meko)"

    def __init__(self):
        self.memories: dict[str, list[dict]] = {}
        self.conversations: dict[str, list[dict]] = {}
        self.artifacts: dict[str, dict] = {}
        self.calls: list[str] = []

    def call(self, tool: str, **args):
        self.calls.append(tool)
        dp = args.get("datapack_id", "default")
        if tool == "memory_add":
            row = {"id": f"mem-{len(self.memories.get(dp, [])) + 1}", "text": args["text"]}
            self.memories.setdefault(dp, []).append(row)
            return row
        if tool == "context_search":
            words = set(args["query"].lower().split())
            hits = [m for m in self.memories.get(dp, [])
                    if words & set(m["text"].lower().split())]
            return {"memory": hits, "knowledge_base": [], "conversation": [],
                    "match_quality": "high" if hits else "low"}
        if tool == "conversation_create":
            cid = f"conv-{len(self.conversations) + 1}"
            self.conversations[cid] = []
            return {"conversation_id": cid}
        if tool == "conversation_add_message":
            self.conversations.setdefault(args["conversation_id"], []).append(args)
            return {"ok": True}
        if tool == "artifact_put":
            digest = hashlib.sha256(base64.b64decode(args["content_base64"])).hexdigest()
            self.artifacts[digest] = args
            return {"content_hash": digest}
        if tool == "artifact_get":
            return self.artifacts.get(args["content_hash"], {"error": "not found"})
        if tool == "memory_promote":
            return {"promoted": args.get("memory_ids", [])}
        if tool == "datapack_list":
            return {"datapacks": [{"name": k} for k in self.memories]}
        return {"ok": True, "tool": tool}


class MekoMCP:
    """Minimal streamable-HTTP MCP client (JSON-RPC 2.0). Stdlib only."""
    name = "Meko Cloud (mcp.mekodata.ai)"
    URL = "https://mcp.mekodata.ai/mcp"

    def __init__(self, api_key: str):
        self.key = api_key
        self.session_id = None
        self._id = 0
        self.calls: list[str] = []
        self._conversations: dict[tuple[str, str], str] = {}
        self._rpc("initialize", {
            "protocolVersion": "2025-03-26",
            "capabilities": {},
            "clientInfo": {"name": "oncebitten", "version": "0.1.0"},
        })
        self._notify("notifications/initialized", {})

    def _headers(self):
        h = {"Authorization": f"Bearer {self.key}",
             "User-Agent": "oncebitten/0.1",
             "Content-Type": "application/json",
             "Accept": "application/json, text/event-stream"}
        if self.session_id:
            h["Mcp-Session-Id"] = self.session_id
        return h

    def _post(self, payload: dict) -> dict:
        req = urllib.request.Request(self.URL, data=json.dumps(payload).encode(),
                                     headers=self._headers(), method="POST")
        with urllib.request.urlopen(req, timeout=30) as resp:
            sid = resp.headers.get("Mcp-Session-Id")
            if sid:
                self.session_id = sid
            body = resp.read().decode()
        if not body.strip():
            return {}
        if body.lstrip().startswith("{"):
            return json.loads(body)
        for line in body.splitlines():          # SSE framing
            if line.startswith("data:"):
                return json.loads(line[5:].strip())
        return {}

    def _rpc(self, method: str, params: dict) -> dict:
        self._id += 1
        out = self._post({"jsonrpc": "2.0", "id": self._id,
                          "method": method, "params": params})
        if "error" in out:
            raise RuntimeError(f"Meko MCP {method}: {out['error']}")
        return out.get("result", {})

    def _notify(self, method: str, params: dict):
        self._post({"jsonrpc": "2.0", "method": method, "params": params})

    def _conversation_for(self, agent: str, datapack: str) -> str:
        """Verified live 27 Dec 2026: nearly every Meko tool requires a
        conversation_id, and a conversation belongs to the agent that
        created it (another agent writing to it gets agent_id_mismatch).
        So each agent gets its own conversation per datapack, created
        lazily with a deterministic session_id."""
        key = (agent, datapack)
        if key not in self._conversations:
            out = self._raw_call("conversation_create", {
                "agent_id": agent,
                "session_id": f"oncebitten-{agent}-{datapack[:8]}",
                "datapack_id": datapack,
                "title": f"OnceBitten {agent} decisions",
            })
            self._conversations[key] = out.get("id") or out.get("conversation_id", "")
        return self._conversations[key]

    def _raw_call(self, tool: str, args: dict):
        result = self._rpc("tools/call", {"name": tool, "arguments": args})
        for block in result.get("content", []):
            if block.get("type") == "text":
                try:
                    return json.loads(block["text"])
                except (ValueError, KeyError):
                    return {"text": block["text"]}
        return result

    def call(self, tool: str, **args):
        self.calls.append(tool)
        if tool != "conversation_create" and "conversation_id" not in args:
            args["conversation_id"] = self._conversation_for(
                args.get("agent_id", "triage"),
                args.get("datapack_id", "default"))
        result = self._rpc("tools/call", {"name": tool, "arguments": args})
        for block in result.get("content", []):
            if block.get("type") == "text":
                try:
                    return json.loads(block["text"])
                except (ValueError, KeyError):
                    return {"text": block["text"]}
        return result


def get_client():
    key = os.environ.get("MEKO_API_KEY", "").strip()
    if key:
        return MekoMCP(key)
    return LocalMeko()
