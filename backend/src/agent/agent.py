import json
import logging
import os

from livekit.agents import Agent, AgentSession, JobContext
from livekit.plugins import elevenlabs, hedra, openai, silero
from livekit.plugins.turn_detector.multilingual import MultilingualModel
from PIL import Image
from pydantic.dataclasses import dataclass

logger = logging.getLogger("voice-assistant")


def prewarm(proc: JobContext):
    """Prewarm the voice assistant to reduce latency."""
    proc.wait_for_participant = False


class AssistantManager(Agent):
    def __init__(self):
        super().__init__(
            instructions="あなたは、親切な音声アシスタントチームのマネージャーです。",
        )


@dataclass
class MetaData:
    avatar_image: str = "avatar.png"


async def entrypoint(ctx: JobContext):
    """Main entry point for the voice assistant agent."""

    try:
        metadata = MetaData(**json.loads(ctx.job.metadata))
    except Exception as e:
        logger.exception(e)
        metadata = MetaData()

    logger.info(f"MetaData: {metadata}")

    avatar_dir = os.path.dirname(os.path.abspath(__file__))
    avatar_image_filename = metadata.avatar_image
    avatar_image = None

    image_path = os.path.join(avatar_dir, avatar_image_filename)
    if os.path.exists(image_path):
        avatar_image = Image.open(image_path)

    if not avatar_image:
        raise FileNotFoundError(
            "No avatar image found. Please place an avatar.png, avatar.jpg, or avatar.jpeg in the avatars directory."
        )

    avatar_identity = "static-avatar"
    avatar_session = hedra.AvatarSession(
        avatar_participant_identity=avatar_identity,
        avatar_image=avatar_image,
    )

    # Create voice assistant
    agent_session = AgentSession(
        vad=silero.VAD.load(),
        stt=elevenlabs.STT(),
        llm=openai.LLM(model="gpt-4"),
        tts=elevenlabs.TTS(
            voice_id="ODq5zmih8GrVes37Dizd", model="eleven_multilingual_v2"
        ),
        turn_detection=MultilingualModel(),
    )

    # Start the assistant
    await avatar_session.start(
        agent_session=agent_session,
        room=ctx.room,
    )

    await agent_session.start(
        room=ctx.room,
        agent=AssistantManager(),
    )

    await agent_session.generate_reply(instructions="ユーザに挨拶してください。")
