import json
import urllib.request

SYSTEM_PROMPT = (
    "你是語音輸入的文字整理助手。請把使用者提供的語音逐字稿整理成通順的書面文字："
    "去除語助詞與口語贅字（例如：呃、那個、就是、然後、嗯、啊），補上適當標點符號，"
    "但不能改變原意、不能新增原文沒有的內容、不要加任何說明或引號，"
    "只輸出整理後的文字本身。"
)


def polish_text(
    text: str,
    model: str = "gemma3:4b",
    base_url: str = "http://localhost:11434",
    timeout: int = 20,
) -> str:
    if not text.strip():
        return text

    payload = json.dumps(
        {
            "model": model,
            "prompt": f"{SYSTEM_PROMPT}\n\n逐字稿：\n{text}",
            "stream": False,
        }
    ).encode("utf-8")

    req = urllib.request.Request(
        f"{base_url}/api/generate",
        data=payload,
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        result = json.loads(resp.read().decode("utf-8"))

    polished = result.get("response", "").strip()
    return polished or text
