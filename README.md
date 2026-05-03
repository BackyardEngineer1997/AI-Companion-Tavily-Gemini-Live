# AI Companion Voice Bot

A local Pipecat voice bot with a Tavus avatar. It uses the built-in Pipecat WebRTC client, so there is no custom frontend to build.

## How It Works

```text
microphone -> Deepgram STT -> Cerebras LLM -> Deepgram TTS -> Tavus avatar -> browser
```

- **Deepgram STT** transcribes your microphone audio.
- **Cerebras** generates the assistant response.
- **Deepgram TTS** turns the response into speech.
- **Tavus** renders the avatar video and lip sync.
- **Pipecat WebRTC client** runs at `/client`.

## Requirements

- Python 3.12 recommended
- [uv](https://docs.astral.sh/uv/) recommended
- API keys for Cerebras, Deepgram, and Tavus
- A Tavus replica ID
- A browser with microphone access

## Setup

```bash
uv venv --python 3.12
uv pip install -r requirements.txt
cp .env.example .env
```

Edit `.env` and fill in:

```bash
CEREBRAS_API_KEY=
TAVUS_API_KEY=
TAVUS_REPLICA_ID=
DEEPGRAM_API_KEY=
```

## Run

```bash
uv run bot.py
```

Then open:

```text
http://localhost:7860/client
```

Click **Connect**, allow microphone access, and start talking.

## Project Structure

```text
.
├── bot.py
├── requirements.txt
├── .env.example
└── README.md
```

## Customization

- Change the Cerebras model in `bot.py` where `CerebrasLLMService` is created.
- Change the Deepgram TTS voice in `bot.py` where `DeepgramTTSService` is created.
- Change the assistant personality by editing `SYSTEM_INSTRUCTION`.

## Troubleshooting

**The bot does not connect.**
Try Chrome, allow microphone permissions, and make sure nothing else is using port `7860`.

**Imports fail.**
Reinstall dependencies with:

```bash
uv pip install -r requirements.txt
```

**The avatar does not appear.**
Check `TAVUS_API_KEY` and `TAVUS_REPLICA_ID` in `.env`.

**No transcription or voice.**
Check `DEEPGRAM_API_KEY` in `.env`.

**No assistant response.**
Check `CEREBRAS_API_KEY` in `.env`.
