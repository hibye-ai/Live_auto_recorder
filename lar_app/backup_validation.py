"""Pure validation for optional sections of legacy configuration backups."""
from __future__ import annotations

from typing import Any


def validate_restore_sections(body: dict[str, Any]) -> str | None:
    """Return the legacy error message, or None when sections are valid."""
    if "channels" in body:
        channels = body["channels"]
        if not isinstance(channels, list) or any(not isinstance(ch, dict) for ch in channels):
            return "channels: 채널 객체 목록이 필요합니다."
        ids = [item.get("id") for item in channels]
        if any(not isinstance(identifier, str) or not identifier.strip() for identifier in ids) or len(ids) != len(set(ids)):
            return "Channels require unique, nonempty IDs."
    if "telegram" in body and (not isinstance(body["telegram"], dict) or any(not isinstance(value, str) for value in body["telegram"].values())):
        return "telegram: JSON 객체가 필요합니다."
    return None
