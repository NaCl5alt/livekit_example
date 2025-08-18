from dotenv import load_dotenv
from livekit.agents import WorkerOptions, cli
from src.agent.agent import entrypoint, prewarm

load_dotenv()

if __name__ == "__main__":
    cli.run_app(
        WorkerOptions(
            entrypoint_fnc=entrypoint,
            prewarm_fnc=prewarm,
            agent_name="livekit-example-agent",
            port=8081,
        )
    )
