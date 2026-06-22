import os
import logging
from dotenv import load_dotenv
from pinecone import Pinecone
from pinecone_plugins.assistant.models.chat import Message
from livekit import agents
from livekit.agents import (
    AgentServer,
    AgentSession,
    Agent,
    inference,
    room_io,
    TurnHandlingOptions,
    function_tool,
    BackgroundAudioPlayer,
    AudioConfig,
    BuiltinAudioClip,
    mcp,
    RoomInputOptions,
)
from livekit.plugins import silero, noise_cancellation, bey
from prompts import RGUKT_CAREER_AGENT_PROMPT

# Load environment variables
load_dotenv(".env.local")

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("career-agent")

# Pinecone Assistant Configuration
PINECONE_API_KEY = os.environ.get("PINECONE_API_KEY")
ASSISTANT_NAME = os.environ.get("ASSISTANT_NAME")

if not PINECONE_API_KEY or not ASSISTANT_NAME:
    logger.error("PINECONE_API_KEY or ASSISTANT_NAME not set in environment")

pc = Pinecone(api_key=PINECONE_API_KEY)
# In newer versions of the Pinecone SDK, the assistant is accessed directly via pc.assistant
# and we use pc.assistant.chat to interact with it.
# We will use the assistant name directly in the chat call.

class CareerAdvisorAgent(Agent):
    def __init__(self) -> None:
        super().__init__(
            instructions=RGUKT_CAREER_AGENT_PROMPT,
        )

# Initialize the Agent Worker Server
server = AgentServer()

@server.rtc_session(agent_name="rgukt-career-agent")
async def entrypoint(ctx: agents.JobContext):
    logger.info(f"Connecting to room {ctx.room.name}")
    await ctx.connect()

    # Define the Pinecone Knowledge Base Tool
    @function_tool
    async def ask_knowledge_base(question: str) -> str:
        """Query the RGUKT knowledge base for specific career advice, eligibility, and university information."""
        logger.info(f"Querying knowledge base: {question}")
        try:
            msg = Message(role="user", content=question)
            # Use the canonical way to chat with a specific assistant
            resp = pc.assistant.chat(assistant_name=ASSISTANT_NAME, messages=[msg])
            return resp.message.content
        except Exception as e:
            logger.error(f"Error querying Pinecone: {e}")
            return "I'm sorry, I'm having trouble accessing my knowledge base right now. Please try again in a moment."

    # Initialize Agent Session with STT, LLM, TTS, and MCP
    session = AgentSession(
        stt=inference.STT("google/multilingual"),
        llm=inference.LLM("google/gemini-1.5-flash"),
        tts=inference.TTS("google/v1"),
        vad=silero.VAD.load(),
        turn_handling=TurnHandlingOptions(
            turn_detection="turn_detector",
        ),
        mcp_servers=[
            mcp.MCPServerHTTP(
                "https://hemanthrgukt.app.n8n.cloud/mcp/29e7efd8-dd35-4689-beb6-732af44fffd3"
            )
        ]
    )

    # Setup BeyondPresence Avatar
    avatar_id = os.environ.get("BEY_AVATAR_ID", "7c9ca52f-d4f7-46e1-a4b8-0c8655857cc3")
    avatar = bey.AvatarSession(avatar_id=avatar_id)
    await avatar.start(session, room=ctx.room)

    # Start the session
    await session.start(
        room=ctx.room,
        agent=CareerAdvisorAgent(),
        room_options=room_io.RoomOptions(
            audio_input=room_io.AudioInputOptions(
                noise_cancellation=noise_cancellation.BVC(),
            ),
        ),
        room_input_options=RoomInputOptions(
            noise_cancellation=noise_cancellation.BVC(),
            video_enabled=True,
        )
    )

    # Add background typing sound during thinking
    background_audio = BackgroundAudioPlayer(
        thinking_sound=[
            AudioConfig(BuiltinAudioClip.KEYBOARD_TYPING, volume=0.5),
            AudioConfig(BuiltinAudioClip.KEYBOARD_TYPING2, volume=0.5),
        ],
    )
    await background_audio.start(room=ctx.room, agent_session=session)

    # Generate the initial greeting
    await session.generate_reply(
        instructions="Greet the student warmly and introduce yourself as the RGUKT Career Advisor. Ask them about their current year and branch.",
        tools=[ask_knowledge_base]
    )

if __name__ == "__main__":
    agents.cli.run_app(server)
