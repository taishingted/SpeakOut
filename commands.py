import os
import urllib.parse
import webbrowser
from typing import Optional


def match_command(text: str, commands: list) -> tuple:
    """Returns (command, remaining_text) if the utterance starts with a
    configured trigger phrase, otherwise (None, None)."""
    stripped = text.strip()
    for cmd in commands:
        for trigger in cmd.get("triggers", []):
            if stripped == trigger:
                return cmd, ""
            if stripped.startswith(trigger):
                rest = stripped[len(trigger):].strip(" ,，:：、")
                return cmd, rest
    return None, None


def run_command(cmd: dict, content: Optional[str]) -> None:
    action = cmd["action"]
    if action == "open_url":
        webbrowser.open(cmd["target"])
    elif action == "obsidian_daily_append":
        vault = cmd.get("vault", "")
        query = f"vault={urllib.parse.quote(vault, safe='')}"
        if content:
            query += f"&content={urllib.parse.quote(content, safe='')}&append"
        os.startfile(f"obsidian://daily?{query}")
    else:
        raise ValueError(f"未知的指令動作: {action}")
