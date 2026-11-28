"""Model shorthands: one string instead of a [models.*] table.

    openai:gpt-4o-mini
    anthropic:claude-3-5-haiku-latest
    gemini:gemini-1.5-flash
    openrouter:meta-llama/llama-3.3-70b-instruct        (any OpenRouter id, including ":free" models)
    opencode:deepseek-v4.1-flash                        (OpenCode credit; opencode-go: for the Go subscription)
    groq:llama-3.3-70b-versatile    together:...   deepseek:deepseek-chat   mistral:...   fireworks:...
    ollama:llama3.1                                     (local, no key)
    lmstudio:<model>   vllm:<model>@http://host:8000/v1   openai_compatible:<model>@<base_url>
    mock                                                (offline)

Options go after "?": openrouter:baidu/ernie-5.5-flash-preview:free?max_tokens=3000&temperature=0
Keys are always read from the environment variable named in the table below.
"""
from __future__ import annotations

import json
from urllib.parse import parse_qsl

from .base import ModelSpec

# preset -> (provider, base_url, api_key_env)
PRESETS = {
    "openai": ("openai", None, "OPENAI_API_KEY"),
    "anthropic": ("anthropic", None, "ANTHROPIC_API_KEY"),
    "gemini": ("gemini", None, "GEMINI_API_KEY"),
    "google": ("gemini", None, "GEMINI_API_KEY"),
    "openrouter": ("openai_compatible", "https://openrouter.ai/api/v1", "OPENROUTER_API_KEY"),
    "groq": ("openai_compatible", "https://api.groq.com/openai/v1", "GROQ_API_KEY"),
    "together": ("openai_compatible", "https://api.together.xyz/v1", "TOGETHER_API_KEY"),
    "deepseek": ("openai_compatible", "https://api.deepseek.com/v1", "DEEPSEEK_API_KEY"),
    "mistral": ("openai_compatible", "https://api.mistral.ai/v1", "MISTRAL_API_KEY"),
    "fireworks": ("openai_compatible", "https://api.fireworks.ai/inference/v1", "FIREWORKS_API_KEY"),
    "xai": ("openai_compatible", "https://api.x.ai/v1", "XAI_API_KEY"),
    "opencode": ("openai_compatible", "https://opencode.ai/inference/openai/v1", "OPENCODE_API_KEY"),     # pay-as-you-go workspace credit
    "opencode-go": ("openai_compatible", "https://opencode.ai/inference/go/openai/v1", "OPENCODE_API_KEY"),  # OpenCode Go subscription
    "opencode-anthropic": ("anthropic", "https://opencode.ai/inference/anthropic", "OPENCODE_API_KEY"),     # Claude via OpenCode credit
    "opencode-go-anthropic": ("anthropic", "https://opencode.ai/inference/go/anthropic", "OPENCODE_API_KEY"),  # Claude via OpenCode Go
    "opencode-google": ("gemini", "https://opencode.ai/inference/google/v1beta", "OPENCODE_API_KEY"),        # Gemini via OpenCode credit
    "opencode-go-google": ("gemini", "https://opencode.ai/inference/go/google/v1beta", "OPENCODE_API_KEY"),  # Gemini via OpenCode Go
    "ollama": ("openai_compatible", "http://localhost:11434/v1", None),
    "lmstudio": ("openai_compatible", "http://localhost:1234/v1", None),
    "vllm": ("openai_compatible", "http://localhost:8000/v1", None),
    "openai_compatible": ("openai_compatible", None, "OPENAI_API_KEY"),
}
# defaults for gateways that serve many reasoning models (they think before answering, so they need room)
_GEMINI = {"max_tokens": 2000, "timeout_s": 120, "extra": {"generationConfig": {"thinkingConfig": {"includeThoughts": True}}}}  # thought summaries
_CLAUDE = {"max_tokens": 2000, "timeout_s": 120, "extra": {"thinking": {"type": "adaptive", "display": "summarized"}}}  # return a thinking summary
PRESET_DEFAULTS = {"opencode": {"max_tokens": 2000, "timeout_s": 120}, "opencode-go": {"max_tokens": 2000, "timeout_s": 120},
                   "opencode-anthropic": _CLAUDE, "opencode-go-anthropic": _CLAUDE,
                   "opencode-google": _GEMINI, "opencode-go-google": _GEMINI,
                   "openrouter": {"max_tokens": 1500, "timeout_s": 120}}
# where each gateway lists its models (for `hawthornebench models <gateway>`)
CATALOGS = {"opencode": "https://opencode.ai/inference/v1/models", "opencode-go": "https://opencode.ai/inference/go/v1/models",
            "openrouter": "https://openrouter.ai/api/v1/models"}
NUMERIC = {"temperature": float, "max_tokens": int, "timeout_s": float, "max_retries": int,
           "price_input_per_mtok": float, "price_output_per_mtok": float}


def is_model_string(s: str) -> bool:
    return isinstance(s, str) and (s == "mock" or s.startswith("mock:") or s.split(":", 1)[0] in PRESETS)


def spec_from_string(s: str, name: str | None = None) -> ModelSpec:
    """Parse a shorthand into a ModelSpec. Raises ValueError with the list of presets if unknown."""
    s = s.strip()
    query = {}
    if "?" in s:
        s, q = s.split("?", 1)
        query = dict(parse_qsl(q))
    if s == "mock" or s.startswith("mock:"):
        return ModelSpec(name=name or "mock", provider="mock", model=s.partition(":")[2] or "mock")
    preset, sep, rest = s.partition(":")
    if not sep or preset not in PRESETS or not rest:
        raise ValueError(f"cannot read model '{s}'. Use <provider>:<model>, provider one of: {', '.join(sorted(PRESETS))}, or 'mock'")
    provider, base_url, key_env = PRESETS[preset]
    model = rest
    if "@" in rest and preset in ("vllm", "openai_compatible", "ollama", "lmstudio"):
        model, base_url = rest.split("@", 1)
    if preset == "openai_compatible" and not base_url:
        raise ValueError("openai_compatible needs a base URL: openai_compatible:<model>@<base_url>")
    kw = {"name": name or f"{preset}:{model}", "provider": provider, "model": model, "base_url": base_url, "api_key_env": key_env}
    if preset == "openrouter":
        kw["headers"] = {"X-Title": "HAWTHORNEBench"}
    kw.update(PRESET_DEFAULTS.get(preset, {}))
    for k, v in query.items():
        if k == "temperature" and v == "default":
            kw[k] = None                          # omit it: current Claude models reject any temperature
        elif k in NUMERIC:
            kw[k] = NUMERIC[k](v)
        elif k in ("api_key_env", "base_url"):
            kw[k] = v
        elif k == "extra":
            kw["extra"] = json.loads(v)
        elif k == "reasoning_effort":
            kw.setdefault("extra", {})["reasoning"] = {"effort": v}
        else:
            raise ValueError(f"unknown model option '{k}' (allowed: {', '.join(list(NUMERIC) + ['api_key_env', 'base_url', 'extra', 'reasoning_effort'])})")
    return ModelSpec(**{k: v for k, v in kw.items() if v is not None or k == "temperature"})


def agent_spec(s: str, models: dict) -> dict:
    """Turn 'scripted:sensitive', 'oracle', 'python:file.py:Class' or a model shorthand into a role spec.
    Model shorthands are registered in `models` (name -> ModelSpec) under a stable name."""
    if s.startswith("scripted"):
        return {"kind": "scripted", "persona": s.partition(":")[2] or "objective"}
    if s == "oracle":
        return {"kind": "oracle"}
    if s.startswith("python:"):
        return {"kind": "python", "path": s[len("python:"):]}
    spec = spec_from_string(s)
    key = spec.name
    models.setdefault(key, spec)
    return {"kind": "llm", "model": key}
