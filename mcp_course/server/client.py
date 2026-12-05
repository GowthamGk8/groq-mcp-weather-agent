import asyncio
import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from mcp_use import MCPAgent, MCPClient

# Load environment variables from project root
BASE_DIR = Path(__file__).resolve().parent
PROJECT_DIR = BASE_DIR.parent

load_dotenv(PROJECT_DIR / ".env")

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY not found in .env file")

async def run_memory_chat():

    # weather.json is in the same folder as client.py
    config_file = BASE_DIR / "weather.json"

    print("Initializing Groq + MCP Agent...")

    client = MCPClient.from_config_file(str(config_file))

    llm = ChatGroq(
        model="openai/gpt-oss-120b",
        api_key=GROQ_API_KEY,
        temperature=0
    )

    agent = MCPAgent(
        llm=llm,
        client=client,
        max_steps=15,
        memory_enabled=True
    )

    print("\n===== Groq MCP Chat =====")
    print("Type 'exit' to quit")
    print("Type 'clear' to clear memory")
    print("=========================")

    try:
        while True:
            user_input = input("\nYou: ").strip()

            if user_input.lower() in ["exit", "quit"]:
                print("Goodbye!")
                break

            if user_input.lower() == "clear":
                agent.clear_conversation_history()
                print("Conversation history cleared.")
                continue

            if not user_input:
                continue

            try:
                print("\nAssistant: ", end="", flush=True)
                response = await agent.run(user_input)
                print(response)

            except Exception as e:
                print(f"\nAgent Error: {e}")

    finally:
        if client and client.sessions:
            await client.close_all_sessions()


if __name__ == "__main__":
    asyncio.run(run_memory_chat())
