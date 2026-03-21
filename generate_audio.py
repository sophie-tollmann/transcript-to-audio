#!/usr/bin/env python3
"""
transcript-to-audio
-------------------
Converts a transcript into audio and sends it via Telegram.

Usage:
    python generate_audio.py                    # uses prompt.txt
    python generate_audio.py --preset podcast   # uses presets/podcast.txt
    python generate_audio.py --preset summary --lang en
    python generate_audio.py --no-llm           # direct transcript → audio
"""

import argparse
import os
import sys
from pathlib import Path

import requests
from dotenv import load_dotenv
from gtts import gTTS

load_dotenv()

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")

BASE_DIR = Path(__file__).parent


def load_text(path: str, label: str) -> str:
    p = Path(path)
    if not p.exists():
        print(f"❌ {label} nicht gefunden: {path}")
        sys.exit(1)
    text = p.read_text(encoding="utf-8").strip()
    if not text:
        print(f"❌ {label} ist leer: {path}")
        sys.exit(1)
    return text


def rewrite_with_claude(transcript: str, prompt: str) -> str:
    if not ANTHROPIC_API_KEY:
        print("❌ ANTHROPIC_API_KEY fehlt in .env oder Umgebungsvariablen")
        print("   → Trage deinen Key in die .env Datei ein oder nutze --no-llm")
        sys.exit(1)

    try:
        import anthropic
    except ImportError:
        print("❌ anthropic nicht installiert: pip install anthropic")
        sys.exit(1)

    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
    full_prompt = f"{prompt}\n\nTranskript:\n{transcript}"
    print("⚙️  Claude verarbeitet Transkript...")
    message = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=4096,
        messages=[{"role": "user", "content": full_prompt}],
    )
    return message.content[0].text


def generate_audio(text: str, output_path: str, lang: str):
    print(f"🎙️  Audio wird generiert ({lang})...")
    tts = gTTS(text=text, lang=lang)
    tts.save(output_path)
    print(f"✅ Audio gespeichert: {output_path}")


def send_to_telegram(audio_path: str):
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        print("❌ TELEGRAM_BOT_TOKEN oder TELEGRAM_CHAT_ID fehlt in .env")
        sys.exit(1)

    print("📤 Sende Audio an Telegram...")
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendAudio"
    with open(audio_path, "rb") as f:
        response = requests.post(
            url,
            data={"chat_id": TELEGRAM_CHAT_ID},
            files={"audio": ("audio.mp3", f, "audio/mpeg")},
        )

    if response.ok:
        print("✅ Audio erfolgreich an Telegram gesendet!")
    else:
        print(f"❌ Telegram Fehler: {response.status_code} — {response.text}")
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(description="Transcript → Audio → Telegram")
    parser.add_argument("--preset", choices=["podcast", "summary", "briefing"],
                        help="Preset-Prompt verwenden")
    parser.add_argument("--lang", default="de", choices=["de", "en"],
                        help="Sprache der Audio (default: de)")
    parser.add_argument("--no-llm", action="store_true",
                        help="Transkript direkt zu Audio, kein LLM-Rewriting")
    args = parser.parse_args()

    # Load transcript
    transcript = load_text(BASE_DIR / "transcript.txt", "transcript.txt")

    # Determine text to speak
    if args.no_llm:
        print("⏩ Kein LLM — Transkript wird direkt als Audio ausgegeben")
        text = transcript
    else:
        if args.preset:
            prompt_path = BASE_DIR / "presets" / f"{args.preset}.txt"
            prompt = load_text(prompt_path, f"presets/{args.preset}.txt")
            print(f"📋 Preset: {args.preset}")
        else:
            prompt = load_text(BASE_DIR / "prompt.txt", "prompt.txt")
            print("📋 Nutze prompt.txt")

        text = rewrite_with_claude(transcript, prompt)

    # Generate audio
    output_path = BASE_DIR / "output.mp3"
    generate_audio(text, str(output_path), args.lang)

    # Send to Telegram
    send_to_telegram(str(output_path))


if __name__ == "__main__":
    main()
