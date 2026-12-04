"""Opt-in recovery of tool calls returned in a non-canonical serialization."""
from __future__ import annotations

import json
import os
import re
from typing import Any

from core.logging import append_debug_log

FLAG = "ARC_TOLERANT_TOOL_PROTOCOL"
READ_TOOLS = {"read_file", "read_shared", "read_shared_group"}
WRAPPERS = ("arguments", "parameters")
BAR = r"[｜|]+DSML[｜|]+\s*"
INVOKE_OPEN = re.compile(rf'<{BAR}invoke name="(\w+)">')
INVOKE = re.compile(rf'<{BAR}invoke name="(\w+)">(.*?)</{BAR}invoke>', re.S)
PARAMETER = re.compile(
    rf'<{BAR}parameter name="(\w+)" string="(true|false)">(.*?)</{BAR}parameter>', re.S)
BLOCK_END = re.compile(rf"</{BAR}(?:tool_|function_)?calls>")
ARRAY_START = re.compile(r"\[\s*\{")


def enabled() -> bool:
    return os.getenv(FLAG, "").strip().lower() in {"1", "true", "yes", "on"}


def adapt_tool_response(text: Any, tools: dict[str, Any]) -> Any:
    if not enabled() or not isinstance(text, str):
        return text
    try:
        whole = json.loads(text)
    except json.JSONDecodeError:
        calls, kind = _extract(text, tools)
    else:
        calls = _normalize([whole] if isinstance(whole, dict) else whole, tools)
        kind = "wrapper_shape"
        if calls == whole:
            return text
    if calls is None:
        return text
    append_debug_log("ProtocolAdapter", f"recovered kind={kind} calls={len(calls)} "
                     f"tools={','.join(sorted({call['tool'] for call in calls}))}")
    return json.dumps(calls, ensure_ascii=False)


def _normalize(sequence: Any, tools: dict[str, Any]) -> list[dict[str, Any]] | None:
    if not isinstance(sequence, list) or not sequence:
        return None
    calls = []
    for item in sequence:
        if not isinstance(item, dict):
            return None
        call = _flatten(item)
        spec = tools.get(call.get("tool")) if isinstance(call.get("tool"), str) else None
        if spec is None:
            return None
        params = set(call) - {"tool"}
        if not set(spec["required"]) <= params <= set(spec["parameters"]):
            return None
        calls.append(call)
    return calls


def _flatten(item: dict[str, Any]) -> dict[str, Any]:
    wrapper = next((key for key in WRAPPERS if isinstance(item.get(key), dict)), None)
    name_key = "tool" if "tool" in item else "name"
    if wrapper is None or set(item) != {name_key, wrapper}:
        return item
    return {"tool": item[name_key], **item[wrapper]}


def _json_batches(text: str, tools: dict[str, Any]) -> list[tuple[int, int, list, str]]:
    decoder, batches, consumed = json.JSONDecoder(), [], 0
    for match in ARRAY_START.finditer(text):
        if match.start() < consumed:
            continue
        try:
            value, end = decoder.raw_decode(text, match.start())
        except json.JSONDecodeError:
            continue
        calls = _normalize(value, tools)
        if calls:
            batches.append((match.start(), end, calls, "surrounding_text"))
            consumed = end
    return batches


def _dsml_batch(text: str, tools: dict[str, Any]) -> list[tuple[int, int, list, str]]:
    first = INVOKE_OPEN.search(text)
    if not first:
        return []
    close = BLOCK_END.search(text, first.start())
    end = close.end() if close else len(text)
    block = text[first.start():end]
    matches = INVOKE.findall(block)
    if len(matches) != len(INVOKE_OPEN.findall(block)):
        return []
    sequence = []
    for name, body in matches:
        call: dict[str, Any] = {"tool": name}
        for key, is_string, value in PARAMETER.findall(body):
            try:
                call[key] = value if is_string == "true" else json.loads(value)
            except json.JSONDecodeError:
                return []
        sequence.append(call)
    calls = _normalize(sequence, tools)
    return [(first.start(), end, calls, "dsml_markup")] if calls else []


def _extract(text: str, tools: dict[str, Any]) -> tuple[list | None, str]:
    dsml = _dsml_batch(text, tools)
    arrays = _json_batches(text, tools)
    if dsml:
        arrays = [batch for batch in arrays if not dsml[0][0] <= batch[0] < dsml[0][1]]
    batches = sorted(dsml + arrays, key=lambda batch: batch[0])
    if not batches:
        return None, ""
    _, _, calls, kind = batches[0]
    reads_only = all(call["tool"] in READ_TOOLS for call in calls)
    if not reads_only and len(batches) > 1:
        return None, ""
    return calls, kind
