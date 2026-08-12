# 🎙️ Speak Out

> 語音輸入到任何地方——螢幕右下角一顆懸浮按鈕，說話、放開、自動貼上。完全在本機執行，免費、離線、不用 API key。

![Platform](https://img.shields.io/badge/platform-Windows-0078D6)
![Python](https://img.shields.io/badge/python-3.10%2B-3776AB)
![Offline](https://img.shields.io/badge/100%25-Local%20%26%20Offline-brightgreen)
![Cost](https://img.shields.io/badge/cost-Free-brightgreen)
![License](https://img.shields.io/badge/license-MIT-yellow)

Speak Out 是一個輕量的語音輸入工具：按一下懸浮按鈕（或按快捷鍵）開始說話，再按一下自動把語音轉成文字、貼到目前游標所在的欄位。語音辨識與文字潤飾都在你自己的電腦上跑，不上傳、不計費、沒有使用額度限制。

> 這是個人開發的獨立專案，與 Typeless（typeless.com）官方產品無任何關係、無合作、無授權。

---

## ✨ 特色

- 🖱️ **懸浮按鈕**：螢幕右下角常駐一顆小按鈕，可拖曳移動，也支援全域快捷鍵（預設 `Ctrl+Space`）從任何視窗觸發
- 🧠 **本機語音辨識**：用 [faster-whisper](https://github.com/SYSTRAN/faster-whisper) 跑 Whisper 模型，免 API key、免費、離線可用
- ✍️ **自動潤飾文字**：轉出文字後自動用本機 [Ollama](https://ollama.com) 去除口語贅字、補上標點，一樣完全免費、離線
- 🗣️ **語音指令**：說「寫日記」直接寫進 Obsidian 今日筆記、說「新增待辦」打開待辦工具，指令可自訂
- 🔒 **隱私優先**：沒有雲端服務、沒有帳號、沒有任何資料離開你的電腦

---

## 📦 安裝

雙擊 [`setup.bat`](setup.bat)，會自動建立虛擬環境並安裝所需套件。

```bash
setup.bat
```

## 🚀 執行

```bash
run.bat
```

- 第一次執行時，右下角按鈕會顯示黃色轉圈圖示，代表正在下載/載入語音模型（`small` 模型約 500MB），完成後變成藍色麥克風圖示即可使用
- 之後就是離線的，除非你換更大的模型
- 想看除錯訊息（console 視窗），改用 `run_console.bat`

## 🎮 使用方式

| 動作 | 效果 |
|---|---|
| **點一下按鈕** 或按 `Ctrl+Space` | 開始錄音（按鈕變紅色） |
| **再點一下** 或再按一次快捷鍵 | 停止錄音、自動轉文字，貼到目前游標位置（用剪貼簿貼上，貼完自動恢復原本剪貼簿內容） |
| **拖曳按鈕** | 移動按鈕位置，會自動記住 |
| **右鍵點按鈕** | 結束程式 |

---

## ✍️ 文字潤飾（免費、離線）

轉出文字後，會自動用本機 Ollama 跑的 `gemma3:4b` 模型潤飾一次：去除「呃、那個、就是」這類口語贅字、補上標點，完全在你電腦上跑，不呼叫任何雲端 API、不耗費任何 token 額度。

- 需要 Ollama 保持在背景執行（`ollama serve` 或桌面版常駐即可），且已 `ollama pull gemma3:4b`
- 如果 Ollama 沒開，潤飾會自動失敗並改貼「原始未潤飾」的文字，不會卡住整個流程
- 不想要這個功能可以在設定檔把 `llm_polish.enabled` 改成 `false`

## 🗣️ 語音指令

說出特定關鍵字開頭的句子，不會被貼上文字，而是觸發對應動作：

| 說的話 | 動作 |
|---|---|
| 「**寫日記**」（可接內容，例如「寫日記 今天完成了語音程式」） | 把後面的內容（也會先潤飾）附加到 Obsidian **Obsidian** vault 的今日日記；只說「寫日記」則單純開啟今日日記 |
| 「**新增待辦**」 | 開啟 Google Tasks (`https://tasks.google.com`) |

這些指令、目標網址、vault 名稱都可以在設定檔的 `voice_commands` 陣列裡自行新增或修改：

```json
{"triggers": ["寫日記", "記筆記"], "action": "obsidian_daily_append", "vault": "Obsidian"}
{"triggers": ["新增待辦"], "action": "open_url", "target": "https://tasks.google.com"}
```

`triggers` 可以放多個同義詞。「寫日記」用的 Obsidian 網址協定需要 Obsidian 已在執行中，且對應 vault 開啟過一次。

---

## ⚙️ 設定

設定檔位於 `%APPDATA%\SpeakOut\config.json`：

| 欄位 | 說明 |
|---|---|
| `model_size` | Whisper 模型大小：`tiny` / `base` / `small` / `medium` / `large-v3`，越大越準但越慢 |
| `device` | `cpu` 或 `cuda`（有 NVIDIA GPU 且裝好 CUDA 可設 `cuda` 加速） |
| `compute_type` | CPU 建議 `int8`；GPU 建議 `float16` |
| `language` | `null` 為自動偵測語言，也可指定 `"zh"`、`"en"` 等強制語言 |
| `hotkey` | 全域快捷鍵，例如 `"ctrl+space"`、`"alt+shift+v"` |
| `restore_clipboard` | 貼上後是否恢復原本剪貼簿內容 |
| `llm_polish.enabled` | 是否開啟 Ollama 潤飾文字 |
| `llm_polish.model` | 使用的 Ollama 模型名稱，預設 `gemma3:4b` |
| `llm_polish.base_url` | Ollama API 位址，預設 `http://localhost:11434` |
| `voice_commands` | 語音指令列表，見上方「語音指令」章節 |

改完設定檔後重新執行 `run.bat` 才會生效。

## 🔁 開機自動啟動（選用）

把 `run.bat` 的捷徑放到「開始」→「執行」→輸入 `shell:startup` 開啟的資料夾裡，就會開機自動啟動。

---

## ⚠️ 已知限制

- 全域快捷鍵與貼上功能使用 `keyboard` 套件模擬按鍵，某些以系統管理員權限執行的應用程式可能無法接收到模擬的按鍵，這種情況下請改用滑鼠點按鈕操作，或以系統管理員身分執行 `run.bat`
- 懸浮按鈕使用 Windows 的「永遠在最上層」視窗旗標；極少數會強制自己保持最上層的應用程式（例如某些全螢幕獨占的遊戲或影片播放器）可能暫時蓋住按鈕，程式每 2.4 秒會自動嘗試重新浮到最上層

## 🛠️ 技術棧

- [PyQt6](https://pypi.org/project/PyQt6/) — 懸浮視窗與 UI
- [faster-whisper](https://github.com/SYSTRAN/faster-whisper) — 本機語音辨識
- [Ollama](https://ollama.com) — 本機 LLM 文字潤飾
- `sounddevice` / `keyboard` / `pyperclip` — 錄音、全域快捷鍵、剪貼簿操作

## 📄 授權

採用 [MIT License](LICENSE)，可自由使用、修改、散布，包含商業用途，僅需保留原始授權聲明。

與 Typeless 官方產品無任何關係、無合作、無授權。
