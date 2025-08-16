#!/usr/bin/env python3
from src.agent.agent import entrypoint, prewarm
from livekit.agents import cli, WorkerOptions
from dotenv import load_dotenv

load_dotenv()

if __name__ == "__main__":
    cli.run_app(WorkerOptions(entrypoint_fnc=entrypoint, prewarm_fnc=prewarm))
