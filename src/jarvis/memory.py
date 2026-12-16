"""Persistent conversation memory stored as a JSON file on disk."""

import json
import os
from pathlib import Path


def default_path() -> Path:
    """Where history lives: $JARVIS_HOME/history.json or ~/.jarvis/history.json."""
    base = os.environ.get("JARVIS_HOME")
    root = Path(base) if base else Path.home() / ".jarvis"
    return root / "history.json"


class Memory:
    def __init__(self, path: str | Path | None = None, max_messages: int = 40):
        self.path = Path(path) if path else default_path()
        self.max_messages = max_messages

    def load(self) -> list[dict]:
        """Return saved user/assistant messages, or [] if nothing usable is stored."""
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return []
        if not isinstance(data, list):
            return []
        return [
            {"role": m["role"], "content": m["content"]}
            for m in data
            if isinstance(m, dict)
            and m.get("role") in ("user", "assistant")
            and isinstance(m.get("content"), str)
        ][-self.max_messages :]

    def save(self, messages: list[dict]) -> bool:
        """Save the most recent non-system messages. Returns False on failure."""
        kept = [m for m in messages if m.get("role") != "system"][-self.max_messages :]
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            tmp = self.path.with_suffix(".tmp")
            tmp.write_text(
                json.dumps(kept, indent=2, ensure_ascii=False), encoding="utf-8"
            )
            tmp.replace(self.path)
        except OSError:
            return False
        return True

    def clear(self) -> None:
        try:
            self.path.unlink()
        except OSError:
            pass
