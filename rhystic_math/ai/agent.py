"""A bounded tool-calling loop for Ollama and OpenAI-compatible local servers."""

from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path

from .core import DISCOVERY_TOOLS, dispatch, openai_tools

DEFAULT_URLS = {"ollama": "http://127.0.0.1:11434", "openai": "http://127.0.0.1:1234/v1"}
LOOPBACK = {"127.0.0.1", "localhost", "::1"}
MAX_RESULT_CHARS = 4_000

SYSTEM = (
    "You answer quantitative finance questions using the Rhystic Math library. Never compute numbers yourself. "
    "First search_functions, then describe_function, then call_function. State which function produced each number "
    "and the main assumption. If a call fails because of how you formatted it, correct the format and retry. "
    "If it fails because the user's own values are invalid, never substitute different values: report the error "
    "and ask the user. This is education, not trading advice."
)
TEXT_PROTOCOL = (
    "\nYou cannot call tools natively. Reply with exactly one JSON object and nothing else.\n"
    'To use a tool: {"tool": NAME, "arguments": {...}}\nTo answer: {"final": "your answer"}\nTools:\n'
)


class AgentError(RuntimeError):
    """A problem the user can act on: server down, model missing, bad response."""


def is_loopback(url: str) -> bool:
    return (urllib.parse.urlparse(url).hostname or "") in LOOPBACK


def _post(url: str, payload: dict | None, timeout: float) -> dict:
    data = None if payload is None else json.dumps(payload).encode()
    headers = {"Content-Type": "application/json"}
    if os.environ.get("RHYSTIC_AI_API_KEY"):
        headers["Authorization"] = f"Bearer {os.environ['RHYSTIC_AI_API_KEY']}"
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data, headers), timeout=timeout) as response:
            return json.load(response)
    except urllib.error.HTTPError as exc:
        raise AgentError(f"server returned {exc.code}: {exc.read(500).decode('utf-8', 'replace')}") from exc
    except (urllib.error.URLError, TimeoutError, ConnectionError) as exc:
        raise AgentError(f"cannot reach {url}: {exc}. Is the model server running?") from exc
    except json.JSONDecodeError as exc:
        raise AgentError(f"invalid response from {url}") from exc


def _first_json(text: str) -> dict | None:
    decoder = json.JSONDecoder()
    for i, ch in enumerate(text):
        if ch == "{":
            try:
                value = decoder.raw_decode(text[i:])[0]
            except json.JSONDecodeError:
                continue
            if isinstance(value, dict) and ("tool" in value or "final" in value):
                return value
    return None


@dataclass
class Agent:
    model: str
    provider: str = "ollama"
    url: str = ""
    mode: str = "auto"            # auto | native | text
    max_steps: int = 8
    timeout: float = 180.0
    num_ctx: int = 8192
    max_tokens: int = 2048
    think: bool = False
    log_dir: Path | None = None
    on_call: object = None        # callable(tool, arguments, output), for display
    messages: list = field(default_factory=list)

    def __post_init__(self):
        if self.provider not in DEFAULT_URLS:
            raise AgentError(f"unknown provider '{self.provider}'; choose from {sorted(DEFAULT_URLS)}")
        self.url = (self.url or DEFAULT_URLS[self.provider]).rstrip("/")

    def prepare(self) -> str:
        """Check the model exists and pick native or text mode."""
        if self.provider == "ollama":
            names = [m["name"] for m in _post(f"{self.url}/api/tags", None, 15).get("models", [])]
            if self.model not in names and f"{self.model}:latest" not in names:
                raise AgentError(f"model '{self.model}' is not installed. Installed: {', '.join(names) or 'none'}")
            capabilities = _post(f"{self.url}/api/show", {"model": self.model}, 30).get("capabilities", [])
            if self.mode == "auto":
                self.mode = "native" if "tools" in capabilities else "text"
            elif self.mode == "native" and "tools" not in capabilities:
                raise AgentError(f"model '{self.model}' does not report tool calling; use --mode text")
        elif self.mode == "auto":
            self.mode = "native"
        return self.mode

    def _system(self) -> str:
        if self.mode != "text":
            return SYSTEM
        return SYSTEM + TEXT_PROTOCOL + "\n".join(
            f"- {t['name']}({', '.join(t['inputSchema']['properties'])}): {t['description']}" for t in DISCOVERY_TOOLS)

    def _chat(self) -> dict:
        payload = {"model": self.model, "messages": self.messages, "stream": False}
        if self.mode == "native":
            payload["tools"] = openai_tools(DISCOVERY_TOOLS)
        if self.provider == "ollama":
            payload["options"] = {"num_ctx": self.num_ctx, "num_predict": self.max_tokens, "temperature": 0}
            payload["think"] = self.think
            reply = _post(f"{self.url}/api/chat", payload, self.timeout).get("message")
        else:
            payload.update(max_tokens=self.max_tokens, temperature=0)
            choices = _post(f"{self.url}/chat/completions", payload, self.timeout).get("choices") or [{}]
            reply = choices[0].get("message")
        if not isinstance(reply, dict):
            raise AgentError("the model server returned no message")
        return reply

    def _log(self, event: str, **data) -> None:
        if self.log_dir is None:
            return
        self.log_dir.mkdir(parents=True, exist_ok=True)
        line = {"time": time.strftime("%Y-%m-%dT%H:%M:%S"), "model": self.model, "event": event, **data}
        with open(self.log_dir / f"{time.strftime('%Y%m%d')}.jsonl", "a", encoding="utf-8") as handle:
            handle.write(json.dumps(line, default=str) + "\n")

    def _run_tool(self, name: str, arguments) -> str:
        output = dispatch(name, arguments)
        self._log("tool", tool=name, arguments=arguments, output=output)
        if self.on_call:
            self.on_call(name, arguments, output)
        text = json.dumps(output)
        return text if len(text) <= MAX_RESULT_CHARS else text[:MAX_RESULT_CHARS] + " ...[truncated]"

    def ask(self, question: str) -> str:
        """Answer one question with at most `max_steps` model turns."""
        if not self.messages:
            self.prepare()
            self.messages = [{"role": "system", "content": self._system()}]
        checkpoint = len(self.messages)
        self.messages.append({"role": "user", "content": question})
        self._log("question", text=question, mode=self.mode)
        try:
            for _ in range(self.max_steps):
                reply = self._chat()
                self.messages.append(reply)
                content = reply.get("content") or ""
                if self.mode == "native":
                    calls = reply.get("tool_calls") or []
                    for call in calls:
                        function = call.get("function") or {}
                        result = self._run_tool(str(function.get("name", "")), function.get("arguments", {}))
                        message = {"role": "tool", "content": result}
                        if self.provider == "openai":
                            message["tool_call_id"] = call.get("id", "")
                        else:
                            message["tool_name"] = function.get("name", "")
                        self.messages.append(message)
                    if calls:
                        continue
                    if content.strip():
                        self._log("answer", text=content)
                        return content.strip()
                    self.messages.append({"role": "user", "content": "Give your answer or call a tool."})
                    continue
                parsed = _first_json(content)
                if parsed is None:
                    self.messages.append({"role": "user", "content": "Reply with one JSON object as instructed."})
                elif "final" in parsed:
                    self._log("answer", text=str(parsed["final"]))
                    return str(parsed["final"])
                else:
                    result = self._run_tool(str(parsed["tool"]), parsed.get("arguments", {}))
                    self.messages.append({"role": "user", "content": f"Tool result: {result}"})
        except (KeyboardInterrupt, AgentError) as exc:
            del self.messages[checkpoint:]
            self._log("interrupted" if isinstance(exc, KeyboardInterrupt) else "error", text=str(exc))
            raise
        self._log("step_limit", steps=self.max_steps)
        return f"Stopped after {self.max_steps} model turns without a final answer."
