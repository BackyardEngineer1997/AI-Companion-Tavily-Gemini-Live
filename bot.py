"""
Pipecat 1.0 voice bot with Tavus avatar.

Architecture:
    mic → STT (Deepgram) → LLM (Gemini) → TTS (Cartesia) → Tavus → speakers + face

You see a humanoid Tavus avatar that lip-syncs with the bot's responses.
Open http://localhost:7860/client in your browser, click "Connect", and talk
to the bot. The avatar greets you first, then waits for your reply.
"""

import os

import aiohttp
from dotenv import load_dotenv
from loguru import logger

from pipecat.audio.vad.silero import SileroVADAnalyzer
from pipecat.frames.frames import LLMRunFrame
from pipecat.pipeline.pipeline import Pipeline
from pipecat.pipeline.runner import PipelineRunner
from pipecat.pipeline.task import PipelineParams, PipelineTask
from pipecat.processors.aggregators.llm_context import LLMContext
from pipecat.processors.aggregators.llm_response_universal import (
    LLMContextAggregatorPair,
)
from pipecat.runner.types import RunnerArguments
from pipecat.runner.utils import create_transport
from pipecat.services.cartesia.tts import CartesiaTTSService
from pipecat.services.deepgram.stt import DeepgramSTTService
from pipecat.services.google.llm import GoogleLLMService
from pipecat.services.tavus.video import TavusVideoService
from pipecat.transports.base_transport import BaseTransport, TransportParams

load_dotenv()


SYSTEM_INSTRUCTION = (
    "You are a friendly, concise voice assistant with a humanoid avatar face. "
    "Your output will be spoken aloud, so respond in short, natural sentences. "
    "Do not use markdown, lists, or special characters."
)

# The bot's opening line — sent as a fake user prompt to trigger the greeting
GREETING_PROMPT = (
    "Please greet the user warmly in one short sentence and ask how you can help today."
)


async def run_bot(transport: BaseTransport, runner_args: RunnerArguments):
    logger.info("Starting Tavus + Gemini bot")

    async with aiohttp.ClientSession() as session:
        stt = DeepgramSTTService(api_key=os.getenv("DEEPGRAM_API_KEY"))

        llm = GoogleLLMService(
            api_key=os.getenv("GOOGLE_API_KEY"),
            model="gemini-2.5-flash-lite",
            system_instruction=SYSTEM_INSTRUCTION,
        )

        tts = CartesiaTTSService(
            api_key=os.getenv("CARTESIA_API_KEY"),
            voice_id=os.getenv(
                "CARTESIA_VOICE_ID",
                "71a7ad14-091c-4e8e-a314-022ece01c121",
            ),
        )

        tavus = TavusVideoService(
            api_key=os.getenv("TAVUS_API_KEY"),
            replica_id=os.getenv("TAVUS_REPLICA_ID"),
            session=session,
        )

        context = LLMContext()
        context_aggregator = LLMContextAggregatorPair(context)

        pipeline = Pipeline(
            [
                transport.input(),
                stt,
                context_aggregator.user(),
                llm,
                tts,
                tavus,
                transport.output(),
                context_aggregator.assistant(),
            ]
        )

        task = PipelineTask(
            pipeline,
            params=PipelineParams(
                enable_metrics=True,
                enable_usage_metrics=True,
            ),
        )

        @transport.event_handler("on_client_connected")
        async def on_client_connected(transport, client):
            logger.info("Client connected — triggering greeting")
            # Inject an explicit greeting instruction as if the user sent it.
            # The LLM responds, the response flows through TTS → Tavus → speakers,
            # and the avatar speaks the greeting before you say anything.
            context.messages.append({"role": "user", "content": GREETING_PROMPT})
            await task.queue_frames([LLMRunFrame()])

        @transport.event_handler("on_client_disconnected")
        async def on_client_disconnected(transport, client):
            logger.info("Client disconnected")
            await task.cancel()

        runner = PipelineRunner(handle_sigint=runner_args.handle_sigint)
        await runner.run(task)


transport_params = {
    "webrtc": lambda: TransportParams(
        audio_in_enabled=True,
        audio_out_enabled=True,
        video_out_enabled=True,
        video_out_width=1024,
        video_out_height=768,
        video_out_is_live=True,
        vad_analyzer=SileroVADAnalyzer(),
    ),
}


async def bot(runner_args: RunnerArguments):
    """Main bot entry point — discovered by `pipecat.runner.run.main`."""
    transport = await create_transport(runner_args, transport_params)
    await run_bot(transport, runner_args)


if __name__ == "__main__":
    from pipecat.runner.run import main

    main()