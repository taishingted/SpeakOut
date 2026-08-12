import sys

import keyboard
from PyQt6.QtCore import QThread, pyqtSignal
from PyQt6.QtWidgets import QApplication

from audio_recorder import AudioRecorder
from commands import match_command, run_command
from config import load_config, save_config
from llm_polish import polish_text
from overlay_button import OverlayButton, State
from text_inserter import insert_text
from transcriber import Transcriber


class ModelLoadWorker(QThread):
    loaded = pyqtSignal(object)
    failed = pyqtSignal(str)

    def __init__(self, model_size, device, compute_type):
        super().__init__()
        self.model_size = model_size
        self.device = device
        self.compute_type = compute_type

    def run(self):
        try:
            transcriber = Transcriber(self.model_size, self.device, self.compute_type)
            self.loaded.emit(transcriber)
        except Exception as exc:  # noqa: BLE001
            self.failed.emit(str(exc))


class TranscribeWorker(QThread):
    finished_ok = pyqtSignal(str)
    failed = pyqtSignal(str)

    def __init__(self, transcriber, audio, language):
        super().__init__()
        self.transcriber = transcriber
        self.audio = audio
        self.language = language

    def run(self):
        try:
            text = self.transcriber.transcribe(self.audio, language=self.language)
            self.finished_ok.emit(text)
        except Exception as exc:  # noqa: BLE001
            self.failed.emit(str(exc))


class PolishWorker(QThread):
    finished_ok = pyqtSignal(str)
    failed = pyqtSignal(str)

    def __init__(self, text, polish_cfg):
        super().__init__()
        self.text = text
        self.polish_cfg = polish_cfg

    def run(self):
        try:
            polished = polish_text(
                self.text,
                model=self.polish_cfg["model"],
                base_url=self.polish_cfg["base_url"],
            )
            self.finished_ok.emit(polished)
        except Exception as exc:  # noqa: BLE001
            self.failed.emit(str(exc))


class App:
    def __init__(self):
        self.cfg = load_config()
        self.transcriber = None
        self.recorder = AudioRecorder()
        self.model_worker = None
        self.transcribe_worker = None
        self.polish_worker = None

        self.button = OverlayButton(initial_pos=(self.cfg["button_x"], self.cfg["button_y"]))
        self.button.set_state(State.LOADING, "正在載入語音模型…")
        self.button.clicked.connect(self.toggle_recording)
        self.button.moved.connect(self.on_button_moved)
        self.button.quitRequested.connect(self.quit)
        self.button.show()

        self._register_hotkey()
        self._start_model_load()

    # ---- setup ---------------------------------------------------------
    def _start_model_load(self):
        self.model_worker = ModelLoadWorker(
            self.cfg["model_size"], self.cfg["device"], self.cfg["compute_type"]
        )
        self.model_worker.loaded.connect(self.on_model_loaded)
        self.model_worker.failed.connect(self.on_model_load_failed)
        self.model_worker.start()

    def _register_hotkey(self):
        try:
            keyboard.add_hotkey(self.cfg["hotkey"], self.button.hotkeyTriggered.emit)
        except Exception as exc:  # noqa: BLE001
            print(f"無法註冊全域快捷鍵 {self.cfg['hotkey']!r}: {exc}")

    # ---- callbacks -------------------------------------------------------
    def _idle_tooltip(self):
        return "點一下開始說話（快捷鍵：%s）" % self.cfg["hotkey"]

    def on_model_loaded(self, transcriber):
        self.transcriber = transcriber
        self.button.set_state(State.IDLE, self._idle_tooltip())

    def on_model_load_failed(self, message):
        print(f"模型載入失敗: {message}")
        self.button.flash_error(f"模型載入失敗: {message}")

    def on_button_moved(self, x, y):
        self.cfg["button_x"] = x
        self.cfg["button_y"] = y
        save_config(self.cfg)

    def toggle_recording(self):
        if self.transcriber is None:
            return  # still loading

        if self.button._state == State.IDLE:
            self.recorder.start()
            self.button.set_state(State.RECORDING, "錄音中…再點一下停止")
        elif self.button._state == State.RECORDING:
            audio = self.recorder.stop()
            self.button.set_state(State.TRANSCRIBING, "轉換文字中…")
            self.transcribe_worker = TranscribeWorker(
                self.transcriber, audio, self.cfg["language"]
            )
            self.transcribe_worker.finished_ok.connect(self.on_transcribed)
            self.transcribe_worker.failed.connect(self.on_transcribe_failed)
            self.transcribe_worker.start()
        # ignore clicks while LOADING / TRANSCRIBING / ERROR

    def on_transcribed(self, text):
        if not text:
            self.button.set_state(State.IDLE, self._idle_tooltip())
            return

        cmd, rest = match_command(text, self.cfg["voice_commands"])
        if cmd is not None:
            self._run_command_with_optional_polish(cmd, rest)
            return

        if self.cfg["llm_polish"]["enabled"]:
            self.button.set_state(State.TRANSCRIBING, "潤飾文字中…")
            self.polish_worker = PolishWorker(text, self.cfg["llm_polish"])
            self.polish_worker.finished_ok.connect(self._paste_and_idle)
            self.polish_worker.failed.connect(lambda err, t=text: self._on_polish_failed(err, t))
            self.polish_worker.start()
        else:
            self._paste_and_idle(text)

    def on_transcribe_failed(self, message):
        print(f"轉換失敗: {message}")
        self.button.flash_error(f"轉換失敗: {message}")

    def _paste_and_idle(self, text):
        self.button.set_state(State.IDLE, self._idle_tooltip())
        if text:
            insert_text(text, restore_clipboard=self.cfg["restore_clipboard"])

    def _on_polish_failed(self, message, original_text):
        print(f"潤飾失敗，改貼原始文字: {message}")
        self._paste_and_idle(original_text)

    def _run_command_with_optional_polish(self, cmd, rest):
        if rest and self.cfg["llm_polish"]["enabled"]:
            self.button.set_state(State.TRANSCRIBING, "整理內容中…")
            self.polish_worker = PolishWorker(rest, self.cfg["llm_polish"])
            self.polish_worker.finished_ok.connect(lambda polished, c=cmd: self._execute_command(c, polished))
            self.polish_worker.failed.connect(lambda err, c=cmd, r=rest: self._execute_command(c, r))
            self.polish_worker.start()
        else:
            self._execute_command(cmd, rest)

    def _execute_command(self, cmd, content):
        try:
            run_command(cmd, content)
            self.button.set_state(State.IDLE, self._idle_tooltip())
        except Exception as exc:  # noqa: BLE001
            print(f"指令執行失敗: {exc}")
            self.button.flash_error(f"指令執行失敗: {exc}")

    def quit(self):
        keyboard.unhook_all_hotkeys()
        QApplication.instance().quit()


def main():
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    controller = App()  # noqa: F841  (keep reference alive)
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
