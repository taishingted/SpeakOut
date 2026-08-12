import json
import os
from pathlib import Path

APP_DIR_NAME = "SpeakOut"

DEFAULT_CONFIG = {
    "model_size": "small",       # tiny / base / small / medium / large-v3
    "device": "cpu",             # "cpu" or "cuda"
    "compute_type": "int8",      # int8 for cpu, float16 for cuda
    "language": None,            # None = auto-detect, or e.g. "zh", "en"
    "hotkey": "ctrl+space",      # global hotkey to toggle recording
    "button_x": None,            # remembered button position (None = default bottom-right)
    "button_y": None,
    "restore_clipboard": True,   # put back whatever was on the clipboard after pasting
    "llm_polish": {
        "enabled": True,         # clean up filler words / add punctuation via a local Ollama model
        "model": "gemma3:4b",
        "base_url": "http://localhost:11434",
    },
    "voice_commands": [
        # Say "寫日記" (optionally followed by what to write) to append to
        # today's Obsidian daily note instead of pasting the text.
        {"triggers": ["寫日記"], "action": "obsidian_daily_append", "vault": "Obsidian"},
        # Say "新增待辦" to open a web-based to-do tool.
        {"triggers": ["新增待辦"], "action": "open_url", "target": "https://tasks.google.com"},
    ],
}


def _config_dir() -> Path:
    base = os.environ.get("APPDATA") or str(Path.home())
    d = Path(base) / APP_DIR_NAME
    d.mkdir(parents=True, exist_ok=True)
    return d


def _config_path() -> Path:
    return _config_dir() / "config.json"


def load_config() -> dict:
    path = _config_path()
    cfg = dict(DEFAULT_CONFIG)
    if path.exists():
        try:
            with open(path, "r", encoding="utf-8") as f:
                cfg.update(json.load(f))
        except (json.JSONDecodeError, OSError):
            pass
    return cfg


def save_config(cfg: dict) -> None:
    path = _config_path()
    with open(path, "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)
