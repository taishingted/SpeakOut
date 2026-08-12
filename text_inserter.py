import time

import keyboard
import pyperclip


def insert_text(text: str, restore_clipboard: bool = True) -> None:
    """Copies text to the clipboard and pastes it into whatever window has focus."""
    if not text:
        return

    previous = None
    if restore_clipboard:
        try:
            previous = pyperclip.paste()
        except Exception:
            previous = None

    pyperclip.copy(text)
    time.sleep(0.05)
    keyboard.send("ctrl+v")

    if restore_clipboard and previous is not None:
        time.sleep(0.3)
        try:
            pyperclip.copy(previous)
        except Exception:
            pass
