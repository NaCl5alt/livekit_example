import logging
import os
from PIL import Image
from livekit.agents import JobContext, WorkerOptions, cli, AgentSession, Agent
from livekit.plugins import elevenlabs, silero, hedra, openai
from livekit.plugins.turn_detector.multilingual import MultilingualModel

logger = logging.getLogger("voice-assistant")

def prewarm(proc: JobContext):
    """Prewarm the voice assistant to reduce latency."""
    proc.wait_for_participant = False


class AssistantManager(Agent):
    def __init__(self):
        super().__init__(
            instructions="あなたは、親切な音声アシスタントチームのマネージャーです。",
        )

async def entrypoint(ctx: JobContext):
    """Main entry point for the voice assistant agent."""

    avatar_dir = os.path.dirname(os.path.abspath(__file__))
    avatar_image = None
    
    for ext in ['.png', '.jpg', '.jpeg']:
        image_path = os.path.join(avatar_dir, f'avatar{ext}')
        if os.path.exists(image_path):
            avatar_image = Image.open(image_path)
            break

    if not avatar_image:
        raise FileNotFoundError("No avatar image found. Please place an avatar.png, avatar.jpg, or avatar.jpeg in the avatars directory.")

    avatar_identity = "static-avatar"
    avatar_session = hedra.AvatarSession(
        avatar_participant_identity=avatar_identity,
        avatar_image=avatar_image,
    )

    # Create voice assistant
    agent_session = AgentSession(
        vad=silero.VAD.load(),
        stt=elevenlabs.STT(),
        llm=openai.LLM(
            model="gpt-4"
        ),
        tts=elevenlabs.TTS(
            voice_id="ODq5zmih8GrVes37Dizd",
            model="eleven_multilingual_v2"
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

if __name__ == "__main__":
    cli.run_app(WorkerOptions(entrypoint_fnc=entrypoint, prewarm_fnc=prewarm))