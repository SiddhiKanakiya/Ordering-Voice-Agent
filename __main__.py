
import asyncio
import os
from dotenv import load_dotenv
from database import engine, Base, AsyncSessionLocal
from livekit import agents
from voice_assistant import VoiceAssistant
from livekit.agents import Agent, AgentSession, RunContext
from livekit.plugins import openai, deepgram, silero, groq
from livekit.plugins import google
import prompt


async def entrypoint(ctx: agents.JobContext):
    """Entry point for the agent."""

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("Connection Successful")
    db = AsyncSessionLocal()

    try:
        assistant = VoiceAssistant(db=db) 
        # search_tool = google.LLM.google_search_tool()
        session = AgentSession(
            stt=deepgram.STT(model="nova-2"),
            # llm=google.LLM(model="gemini-2.0-flash-lite"),
            llm=openai.LLM(model="gpt-4o-mini"),
            # llm = groq.LLM(model="llama-3.3-70b-versatile"),
            tts=deepgram.TTS(model="aura-asteria-en"),
            vad=silero.VAD.load(),
        )

        await session.start(room=ctx.room, agent=assistant)

        await session.generate_reply(
            instructions=prompt.AGENT_CALLER_GREETING
        )

        while ctx.room.is_connected():
            await asyncio.sleep(1)

           # Wait until room disconnects
        await ctx.wait_for_disconnect()

    finally:
        await db.close()
        print("Database session closed for this call.")

if __name__ == "__main__":
    load_dotenv(".env")
    # Run the agent
    print("here")
    agents.cli.run_app(agents.WorkerOptions(entrypoint_fnc=entrypoint, agent_name = "Liza"))
