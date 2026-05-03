import os

import aiohttp
from dotenv import load_dotenv
from loguru import logger

from pipecat.audio.vad.silero import SileroVADAnalyzer
from pipecat.audio.vad.vad_analyzer import VADParams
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
from pipecat.services.cerebras.llm import CerebrasLLMService
from pipecat.services.deepgram.stt import DeepgramSTTService, LiveOptions
from pipecat.services.deepgram.tts import DeepgramTTSService
from pipecat.services.tavus.video import TavusVideoService
from pipecat.transports.base_transport import BaseTransport, TransportParams

load_dotenv()


SYSTEM_INSTRUCTION = (
    "You are a friendly voice assistant with a humanoid avatar. "
    "Always respond in 1-2 short sentences. Never longer. "
    "No markdown, no lists, no special characters. "
    "Be concise even when explaining complex topics."
)

# The bot's opening line — sent as a fake user prompt to trigger the greeting
GREETING_PROMPT = (
    "Please greet the user warmly in one short sentence and ask how you can help today."
)


async def run_bot(transport: BaseTransport, runner_args: RunnerArguments):
    logger.info("Starting Tavus + Cerebras bot")

    async with aiohttp.ClientSession() as session:
        stt = DeepgramSTTService(
            api_key=os.getenv("DEEPGRAM_API_KEY"),
            live_options=LiveOptions(
                model="nova-3",
                smart_format=True,
                interim_results=False,
                endpointing=200,
            ),
        )

        llm = CerebrasLLMService(
            api_key=os.getenv("CEREBRAS_API_KEY"),
            model="llama3.1-8b",
        )

        tts = DeepgramTTSService(
            api_key=os.getenv("DEEPGRAM_API_KEY"),
            voice="aura-2-thalia-en",
        )

        tavus = TavusVideoService(
            api_key=os.getenv("TAVUS_API_KEY"),
            replica_id=os.getenv("TAVUS_REPLICA_ID"),
            session=session,
        )

        context = LLMContext(messages=[{"role": "system", "content": SYSTEM_INSTRUCTION}])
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
        vad_analyzer=SileroVADAnalyzer(params=VADParams(stop_secs=0.3)),
    ),
}


async def bot(runner_args: RunnerArguments):
    """Main bot entry point — discovered by `pipecat.runner.run.main`."""
    transport = await create_transport(runner_args, transport_params)
    await run_bot(transport, runner_args)


if __name__ == "__main__":
    from pipecat.runner.run import main

    main()
