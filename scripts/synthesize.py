#!/usr/bin/env python3
"""Azure Speech TTS: synthesize zh-TW neural speech (HsiaoChen) to WAV.
Runs inside GitHub Actions. Key comes from the AZURE_SPEECH_KEY repo secret.
Usage: synthesize.py <text_file> <output_wav>
"""
import os
import sys
import urllib.request

HOST = "eastasia.tts.speech.microsoft.com"
URL = f"https://{HOST}/cognitiveservices/v1"
VOICE = "zh-TW-HsiaoChenNeural"
RATE = "-8%"


def esc(s: str) -> str:
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
             .replace('"', "&quot;").replace("'", "&apos;"))


def main() -> None:
    text_file, out_path = sys.argv[1], sys.argv[2]
    key = os.environ["AZURE_SPEECH_KEY"]
    with open(text_file, encoding="utf-8") as f:
        text = f.read().strip()
    ssml = (
        "<speak version='1.0' xml:lang='zh-TW'>"
        f"<voice name='{VOICE}'><prosody rate='{RATE}'>"
        + "<break time='300ms'/>".join(esc(p) for p in text.split("\n") if p.strip())
        + "</prosody></voice></speak>"
    )
    req = urllib.request.Request(URL, data=ssml.encode("utf-8"), method="POST")
    req.add_header("Content-Type", "application/ssml+xml")
    req.add_header("X-Microsoft-OutputFormat", "riff-24khz-16bit-mono-pcm")
    req.add_header("Ocp-Apim-Subscription-Key", key)
    req.add_header("User-Agent", "fortune-narration-actions")
    with urllib.request.urlopen(req, timeout=120) as resp:
        audio = resp.read()
    with open(out_path, "wb") as f:
        f.write(audio)
    print(f"saved {out_path} {len(audio)} bytes")


if __name__ == "__main__":
    main()
