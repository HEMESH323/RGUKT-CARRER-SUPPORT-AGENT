from dotenv import load_dotenv
from prompts import RGUKT_CAREER_AGENT_PROMPT
from livekit import agents
from livekit.agents import AgentServer, AgentSession, Agent, inference, room_io, TurnHandlingOptions
from livekit.plugins import ai_coustics, silero, noise_cancellation
from livekit.plugins.turn_detector.multilingual import MultilingualModel
import os
from pinecone import Pinecone
from livekit.agents import function_tool
from livekit.agents import BackgroundAudioPlayer, AudioConfig, BuiltinAudioClip
from livekit.agents import mcp
from livekit.plugins import bey
from livekit.agents import RoomInputOptions
# Load local environment flags
load_dotenv(".env.local")

# Pinecone Assistant Configuration
ASSISTANT_NAME = os.environ["ASSISTANT_NAME"]
pc = Pinecone(api_key=os.environ["PINECONE_API_KEY"])


class Assistant(Agent):
    def __init__(self) -> None:
        super().__init__(
            instructions="""You are a helpful voice AI assistant.
            You eagerly assist users with their questions by providing information from your extensive knowledge.
            Your responses are concise, to the point, and without any complex formatting or punctuation including emojis, asterisks, or other symbols.
            You are curious, friendly, and have a sense of humor.""",
        )


# Initialize the Agent Worker Server
server = AgentServer()

@server.rtc_session(agent_name="my-agent")
async def my_agent(ctx: agents.JobContext):
    # CRITICAL FIX: You must explicitly connect to the room before initializing the session
    await ctx.connect()

    session = AgentSession(
        stt=inference.STT("google/multilingual"),
        llm=inference.LLM("google/gemini-1.5-flash"),
        tts=inference.TTS("google/v1"),
        vad=silero.VAD.load(),
        turn_handling=TurnHandlingOptions(
            turn_detection="turn_detector",  # Utilizes the loaded MultilingualModel implicitly
        ),
        mcp_servers=[
            mcp.MCPServerHTTP(
                "https://hemanthrgukt.app.n8n.cloud/mcp/29e7efd8-dd35-4689-beb6-732af44fffd3"
            )
        ]
    )

    @function_tool
    async def ask_knowledge_base(question: str) -> str:
        """Query the Pinecone Assistant knowledge base."""
        resp = pc.assistants.chat(
            assistant_name=ASSISTANT_NAME,
            messages=[{"role": "user", "content": question}]
        )
        return resp.message.content

    avatar = bey.AvatarSession(
        avatar_id="7c9ca52f-d4f7-46e1-a4b8-0c8655857cc3"
    )

    await avatar.start(session, room=ctx.room)

    # Start processing the connected room's media pipelines
    await session.start(
        room=ctx.room,
        agent=Assistant(),
        room_options=room_io.RoomOptions(
            audio_input=room_io.AudioInputOptions(
                noise_cancellation=ai_coustics.audio_enhancement(
                    model=ai_coustics.EnhancerModel.QUAIL_VF_S
                ),
            ),
        ),
        room_input_options=RoomInputOptions(
            noise_cancellation=noise_cancellation.BVC(),
            video_enabled=True,
        )
    )

    background_audio = BackgroundAudioPlayer(
        thinking_sound=[
            AudioConfig(BuiltinAudioClip.KEYBOARD_TYPING, volume=1),
            AudioConfig(BuiltinAudioClip.KEYBOARD_TYPING2, volume=1),
        ],
    )

    await background_audio.start(room=ctx.room, agent_session=session)

    # Instruct the pipeline to generate an opening greeting 
    await session.generate_reply(
        instructions=RGUKT_CAREER_AGENT_PROMPT,
        tools=[ask_knowledge_base]
    )


if __name__ == "__main__":
    agents.cli.run_app(server)