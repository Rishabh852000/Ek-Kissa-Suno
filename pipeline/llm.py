"""Thin wrapper that returns validated Pydantic objects from an LLM.

Claude (default, paid) or Google Gemini (free tier): a model name starting with "gemini"
in config.yaml switches to Gemini and reads GEMINI_API_KEY."""
from __future__ import annotations

from typing import TypeVar

import json
import os
import time

import anthropic
import requests
from pydantic import BaseModel, ValidationError

T = TypeVar("T", bound=BaseModel)

_client: anthropic.Anthropic | None = None


def client() -> anthropic.Anthropic:
    global _client
    if _client is None:
        _client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY
    return _client


def ask_structured(system: str, prompt: str, schema: type[T], model: str, max_tokens: int = 16000) -> T:
    if model.startswith("gemini"):
        return _gemini(system, prompt, schema, model)
    return _claude(system, prompt, schema, model, max_tokens)


def _gemini(system: str, prompt: str, schema: type[T], model: str) -> T:
    """Gemini via its REST API, JSON mode; the answer is validated against `schema` (one repair retry)."""
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        raise RuntimeError("GEMINI_API_KEY is not set (get a free key at https://aistudio.google.com/apikey)")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    full = (f"{prompt}\n\nReply with ONE JSON object that matches this JSON Schema exactly "
            f"(all fields required, use null where allowed):\n{json.dumps(schema.model_json_schema(), ensure_ascii=False)}")
    contents = [{"role": "user", "parts": [{"text": full}]}]
    last_err = ""
    for attempt in range(4):
        try:
            r = requests.post(url, headers={"x-goog-api-key": key}, timeout=300, json={
                "systemInstruction": {"parts": [{"text": system}]},
                "contents": contents,
                "generationConfig": {"responseMimeType": "application/json", "temperature": 1.0, "maxOutputTokens": 32000},
            })
        except requests.RequestException as e:      # dropped connection / timeout: wait and retry
            last_err = repr(e); time.sleep(15 * (attempt + 1)); continue
        if r.status_code in (429, 500, 503):          # free-tier rate limit / busy: wait and retry
            last_err = f"HTTP {r.status_code}: {r.text[:300]}"; time.sleep(20 * (attempt + 1)); continue
        r.raise_for_status()
        cand = (r.json().get("candidates") or [{}])[0]
        text = "".join(p.get("text", "") for p in cand.get("content", {}).get("parts", []))
        try:
            return schema.model_validate_json(text)
        except ValidationError as e:
            last_err = str(e)[:3000]
            contents += [{"role": "model", "parts": [{"text": text}]},
                         {"role": "user", "parts": [{"text": f"That JSON did not match the schema:\n{last_err}\nSend the corrected full JSON object only."}]}]
    raise RuntimeError(f"Gemini did not return valid output: {last_err}")


def _claude(system: str, prompt: str, schema: type[T], model: str, max_tokens: int = 16000) -> T:
    """One Claude call whose answer is parsed into `schema`.

    Server-side fallbacks are on: if the model declines on a safety
    classifier, the API re-runs the request on a suitable fallback model.
    """
    resp = client().beta.messages.parse(
        model=model,
        max_tokens=max_tokens,
        system=system,
        messages=[{"role": "user", "content": prompt}],
        output_format=schema,
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
    )
    if resp.stop_reason == "refusal":
        raise RuntimeError(f"Claude declined this request: {getattr(resp, 'stop_details', None)}")
    if resp.stop_reason == "max_tokens":
        raise RuntimeError("Claude's answer was cut off (max_tokens). Increase max_tokens.")
    if resp.parsed_output is None:
        raise RuntimeError("Claude returned no parseable output")
    return resp.parsed_output
