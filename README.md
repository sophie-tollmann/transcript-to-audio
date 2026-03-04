# transcript-to-audio

Transcript → LLM (Gemini) → Audio → Telegram

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env
# .env mit deinen Keys befüllen
```

## Nutzung

```bash
# Transkript einfügen
# transcript.txt mit Inhalt befüllen

# Podcast erstellen (kein Anpassen nötig)
python generate_audio.py --preset podcast

# Kurze Zusammenfassung
python generate_audio.py --preset summary

# Morgenbriefing
python generate_audio.py --preset briefing

# Eigener Stil (prompt.txt bearbeiten)
python generate_audio.py

# Direkt ohne LLM
python generate_audio.py --no-llm

# Englisch
python generate_audio.py --preset podcast --lang en
```

## Modi

| Modus | Befehl | Beschreibung |
|---|---|---|
| Podcast | `--preset podcast` | Transkript → Podcast → Audio |
| Zusammenfassung | `--preset summary` | Kurzfassung → Audio |
| Briefing | `--preset briefing` | Morgenbriefing → Audio |
| Custom | _(kein Flag)_ | Nutzt `prompt.txt` |
| Raw | `--no-llm` | Direkt Transkript → Audio |

## Gemini API Key

Kostenlose Credits: [aistudio.google.com](https://aistudio.google.com) → API Key generieren → in `.env` eintragen.
