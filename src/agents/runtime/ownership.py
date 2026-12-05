from __future__ import annotations

import os
from typing import Any

FLAG = "ARC_EXTEND_OWNED_BACKEND"


def extension_enabled(node_id: str) -> bool:
    enabled = os.environ.get(FLAG, "").strip().lower() in {"1", "true", "yes", "on"}
    return enabled and not node_id.startswith("GLOBAL:")


def locked_for_node(record: dict[str, Any], node_id: str) -> bool:
    if str(record.get("interface_id", "")).startswith("GLOBAL:"):
        return str(record.get("interface_id", "")).startswith("GLOBAL:DB:") or node_id not in record.get("req_ids", [])
    return node_id not in record.get("req_ids", []) and not extension_enabled(node_id)


def owner_layer(path: str, records: list[dict[str, Any]], node_id: str) -> str | None:
    if not extension_enabled(node_id):
        return None
    for record in records:
        if (record.get("file_path") == path and record.get("type") in {"API", "FUNC", "DB"}
                and not str(record.get("interface_id", "")).startswith("GLOBAL:")):
            return str(record["type"])
    return None
