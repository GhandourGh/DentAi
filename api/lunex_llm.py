"""Language-model providers for Lunex.

Ollama is the default and keeps everything on this machine. Any OpenAI-compatible
chat-completions API can be used instead by setting LUNEX_LLM_PROVIDER=openai.

Messages passed to ``complete`` use one neutral shape so the chat code does not
depend on a provider:
  {"role": "assistant", "content": str, "tool_calls": [{"id", "name", "arguments": dict}]}
  {"role": "tool", "tool_call_id": str, "name": str, "content": str}
"""

import json
import os
import time

import requests

from dentai import config

STREAM_DEADLINE = 55


class ModelError(ValueError):
    """The model service failed or returned something unusable."""


def _tool_arguments(raw):
    if isinstance(raw, dict):
        return raw
    try:
        value = json.loads(raw or "{}")
    except (TypeError, ValueError):
        return {}
    return value if isinstance(value, dict) else {}


class OllamaProvider:
    name = "ollama"

    def __init__(self, model, url=None):
        self.model = model
        self.url = (url or config.OLLAMA_URL).rstrip("/")

    def _messages(self, messages):
        converted = []
        for message in messages:
            if message.get("tool_calls"):
                converted.append({"role": "assistant", "content": message.get("content") or "", "tool_calls": [
                    {"function": {"name": call["name"], "arguments": call["arguments"]}} for call in message["tool_calls"]
                ]})
            elif message["role"] == "tool":
                converted.append({"role": "tool", "content": message["content"], "tool_name": message["name"]})
            else:
                converted.append({"role": message["role"], "content": message["content"]})
        return converted

    def extract(self, system, transcript, schema):
        response = requests.post(self.url + "/api/chat", json={
            "model": self.model, "stream": False, "format": schema,
            "options": {"temperature": 0, "num_predict": 320},
            "messages": [{"role": "system", "content": system},
                         {"role": "user", "content": json.dumps(transcript, ensure_ascii=False)}],
        }, timeout=(3, 35))
        response.raise_for_status()
        return response.json()["message"]["content"]

    def complete(self, messages, tools):
        response = requests.post(self.url + "/api/chat", json={
            "model": self.model, "stream": False, "messages": self._messages(messages), "tools": tools,
            "options": {"num_predict": 320, "num_ctx": 8192, "temperature": 0.1},
        }, timeout=(3, 60))
        response.raise_for_status()
        data = response.json()
        if "error" in data:
            raise ModelError("Ollama returned an error")
        message = data.get("message") or {}
        calls = [{"id": f"call_{index}", "name": call["function"]["name"],
                  "arguments": _tool_arguments(call["function"].get("arguments"))}
                 for index, call in enumerate(message.get("tool_calls") or []) if call.get("function", {}).get("name")]
        return {"content": message.get("content") or "", "tool_calls": calls}

    def stream(self, messages):
        with requests.post(self.url + "/api/chat", json={
            "model": self.model, "messages": messages, "stream": True,
            "options": {"num_predict": 240, "num_ctx": 4096, "temperature": 0.2},
        }, stream=True, timeout=(3, 35)) as upstream:
            upstream.raise_for_status()
            deadline = time.monotonic() + STREAM_DEADLINE
            for line in upstream.iter_lines(chunk_size=256):
                if time.monotonic() > deadline:
                    raise requests.Timeout("Model response exceeded deadline")
                if not line:
                    continue
                chunk = json.loads(line)
                if "error" in chunk:
                    raise ModelError("Ollama returned an error")
                yield chunk.get("message", {}).get("content", "")
                if chunk.get("done"):
                    return
            raise ModelError("Model did not complete its response")

    def ready(self):
        model = self.model if ":" in self.model.rsplit("/", 1)[-1] else f"{self.model}:latest"
        try:
            response = requests.get(self.url + "/api/tags", timeout=(.6, 1), allow_redirects=False)
            if response.status_code != 200:
                return False
            items = response.json().get("models")
            return isinstance(items, list) and any(
                isinstance(item, dict) and model in (item.get("name"), item.get("model")) for item in items)
        except (requests.RequestException, AttributeError, ValueError):
            return False


class OpenAICompatibleProvider:
    """Any service exposing /chat/completions (OpenAI, Groq, Mistral, OpenRouter, vLLM, LM Studio...)."""

    name = "openai"

    def __init__(self, model, url, key):
        self.model = model
        self.url = url.rstrip("/")
        self.headers = {"Authorization": f"Bearer {key}"} if key else {}

    def _messages(self, messages):
        converted = []
        for message in messages:
            if message.get("tool_calls"):
                converted.append({"role": "assistant", "content": message.get("content") or None, "tool_calls": [
                    {"id": call["id"], "type": "function",
                     "function": {"name": call["name"], "arguments": json.dumps(call["arguments"], ensure_ascii=False)}}
                    for call in message["tool_calls"]]})
            elif message["role"] == "tool":
                converted.append({"role": "tool", "tool_call_id": message["tool_call_id"], "content": message["content"]})
            else:
                converted.append({"role": message["role"], "content": message["content"]})
        return converted

    def _post(self, payload, **kwargs):
        return requests.post(self.url + "/chat/completions", headers=self.headers,
                             json={"model": self.model, **payload}, **kwargs)

    def extract(self, system, transcript, schema):
        response = self._post({
            "temperature": 0, "max_tokens": 320,
            "response_format": {"type": "json_schema", "json_schema": {"name": "result", "schema": schema}},
            "messages": [{"role": "system", "content": system},
                         {"role": "user", "content": json.dumps(transcript, ensure_ascii=False)}],
        }, timeout=(3, 35))
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"]

    def complete(self, messages, tools):
        response = self._post({"temperature": 0.1, "max_tokens": 320, "messages": self._messages(messages),
                               "tools": tools}, timeout=(3, 60))
        response.raise_for_status()
        message = response.json()["choices"][0]["message"]
        calls = [{"id": call.get("id") or f"call_{index}", "name": call["function"]["name"],
                  "arguments": _tool_arguments(call["function"].get("arguments"))}
                 for index, call in enumerate(message.get("tool_calls") or [])]
        return {"content": message.get("content") or "", "tool_calls": calls}

    def stream(self, messages):
        with self._post({"temperature": 0.2, "max_tokens": 240, "stream": True, "messages": messages},
                        stream=True, timeout=(3, 35)) as upstream:
            upstream.raise_for_status()
            deadline = time.monotonic() + STREAM_DEADLINE
            for line in upstream.iter_lines(chunk_size=256):
                if time.monotonic() > deadline:
                    raise requests.Timeout("Model response exceeded deadline")
                if not line or not line.startswith(b"data:"):
                    continue
                data = line[5:].strip()
                if data == b"[DONE]":
                    return
                choices = json.loads(data).get("choices") or [{}]
                yield (choices[0].get("delta") or {}).get("content") or ""
            raise ModelError("Model did not complete its response")

    def ready(self):
        try:
            response = requests.get(self.url + "/models", headers=self.headers, timeout=(1, 3), allow_redirects=False)
            return response.status_code == 200
        except requests.RequestException:
            return False


def configured_provider(default_model):
    """Build the provider chosen by LUNEX_LLM_PROVIDER (ollama by default)."""
    kind = os.getenv("LUNEX_LLM_PROVIDER", "ollama").strip().lower()
    model = os.getenv("LUNEX_LLM_MODEL", "").strip() or default_model
    if kind == "openai":
        url = os.getenv("LUNEX_LLM_BASE_URL", "").strip()
        if not url:
            raise RuntimeError("LUNEX_LLM_BASE_URL is required when LUNEX_LLM_PROVIDER=openai")
        return OpenAICompatibleProvider(model, url, os.getenv("LUNEX_LLM_API_KEY", "").strip())
    if kind != "ollama":
        raise RuntimeError(f"Unknown LUNEX_LLM_PROVIDER: {kind}")
    return OllamaProvider(model)
