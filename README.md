# Simple Voice Bot

A minimal, real-time voice assistant built with [Pipecat](https://pipecat.ai) and [Gemini Live](https://ai.google.dev/gemini-api/docs/live). Talk to it in your browser — sub-second responses, natural interruptions, ~100 lines of code.

## What this is

A working voice bot you can run locally in under 5 minutes. Audio goes from your mic, through Gemini Live (which handles speech-to-text, language modeling, and text-to-speech in one service), and back to your speakers — all over a peer-to-peer WebRTC connection running on your own machine. No cloud deployment, no Daily/Twilio account, no infrastructure.

## How it works

```
microphone → user context → Gemini Live → speakers → assistant context
```

That's the entire pipeline. Pipecat lets you express it as a Python list. Gemini Live collapses what used to be three separate services (STT, LLM, TTS) into a single bidirectional stream, which is why responses feel instant and you can interrupt the bot mid-sentence.

## Requirements

- **Python 3.12** (3.11 works too)
- **[uv](https://docs.astral.sh/uv/)** — recommended, handles Python and dependencies in one tool
- A **Gemini API key** — get one free at [aistudio.google.com/apikey](https://aistudio.google.com/apikey)
- A working microphone and speakers (use headphones to avoid echo)

## Setup

```bash
# Clone and enter the project
git clone <your-repo-url>
cd Simple-Voice-Bot

# Create the virtual environment and install dependencies
uv venv --python 3.12
uv pip install -r requirements.txt

# Configure your API key
cp .env.example .env
# Edit .env and paste your Gemini API key
```

If you don't have `uv` yet:

```bash
# macOS
brew install uv

# Linux / Windows
curl -LsSf https://astral.sh/uv/install.sh | sh
```

## Run it

```bash
uv run bot.py
```

Open **http://localhost:7860/client** in your browser, click **Connect**, allow microphone access, and start talking.

First run takes about 20 seconds while Pipecat downloads the Silero voice activity detection model. Subsequent runs are instant.

## Customization

### Change the voice

In `bot.py`, swap the `voice_id` for any of these:

- `Charon` (default — calm, neutral male)
- `Aoede` (warm female)
- `Fenrir` (deeper male)
- `Kore` (bright female)
- `Puck` (playful, expressive)

### Change the personality

Edit the `SYSTEM_INSTRUCTION` string at the top of `bot.py`. The bot will become whatever you describe — a sarcastic friend, a medieval knight, a calm meditation guide. Just remember to keep the part that says "your output will be spoken aloud" so it doesn't reply in markdown bullet points.

### Change the model

Try `models/gemini-2.5-flash-native-audio-preview-09-2025` for more expressive prosody (the bot can whisper, sound excited, etc.) at the cost of slightly higher latency.

## Project structure

```
Simple-Voice-Bot/
├── bot.py              # The entire bot — pipeline, LLM service, event handlers
├── requirements.txt    # Pinned dependencies
├── .env.example        # Template for API keys
├── .python-version     # Python 3.12 (auto-picked up by uv, pyenv, asdf)
└── README.md
```

## Pinned versions

| Component | Version |
|---|---|
| Python | 3.12 |
| pipecat-ai | 1.0.0 |
| python-dotenv | 1.2.2 |
| loguru | 0.7.3 |

These are pinned in `requirements.txt`. If you see import errors after pulling new code, the most likely cause is a Pipecat API change — make sure your installed version matches.

## Troubleshooting

**Bot doesn't greet me on connect.**
Gemini Live needs something to respond to. The `on_client_connected` handler injects a "Hello!" user message into the context to trigger the greeting. If you removed that line, add it back.

**`ModuleNotFoundError` on import.**
Pipecat reorganized a lot of import paths in 1.0.0. If you're following an older tutorial, the imports won't match. Check that `pipecat-ai==1.0.0` is installed: `uv pip show pipecat-ai`.

**`pyexpat` symbol error on macOS.**
This is a known Homebrew Python issue on macOS Tahoe. The fix is using `uv` (which ships its own Python and avoids the system library entirely) — that's why this project recommends `uv` over plain `venv`.

**WebRTC won't connect.**
Try a different browser (Chrome works most reliably). Disable any VPN or firewall that might block UDP traffic.

**Audio is choppy or laggy.**
Check your network — Gemini Live streams audio in real time and is sensitive to packet loss. Wired ethernet beats Wi-Fi for this kind of workload.

## What's next

This is intentionally minimal so you can see how everything fits together. Some directions to explore from here:

- **Add tools/function calling** — let the bot check your calendar, search the web, or control smart home devices.
- **Deploy to production** — swap the `webrtc` transport for `daily` and you have a hosted bot at scale.
- **Add a phone number** — Pipecat supports Twilio, Telnyx, and Plivo with a one-line transport change.
- **Custom UI** — the prebuilt client at `/client` is for testing. Build your own with [@pipecat-ai/client-js](https://www.npmjs.com/package/@pipecat-ai/client-js).

## Credits

- [Pipecat](https://github.com/pipecat-ai/pipecat) by Daily — the framework doing all the heavy lifting
- [Gemini Live](https://ai.google.dev/gemini-api/docs/live) by Google — real-time multimodal model
- [Silero VAD](https://github.com/snakers4/silero-vad) — voice activity detection

## License

MIT
