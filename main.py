import asyncio
import json
import os
from dotenv import load_dotenv
from google_agent import chat_generator, SYSTEM_PROMPT

load_dotenv()

async def run_agent_cli():
    """CLI version of the agent loop."""
    chat_history = [{"role": "system", "content": SYSTEM_PROMPT}]
    
    print("Welcome to your Google Assistant! How can I help you today?")
    
    while True:
        try:
            user_input = input("> ")
            if user_input.lower() in ["exit", "quit", "q"]:
                break
                
            chat_history.append({"role": "user", "content": user_input})
            
            # Use the shared async generator from the package
            async for event in chat_generator(chat_history):
                if event["type"] == "content":
                    print(event["delta"], end="", flush=True)
                elif event["type"] == "tool_call":
                    print(f"\n[🛠️ Calling: {event['name']} with {json.dumps(event['args'])}]")
                elif event["type"] == "tool_result":
                    print(f"[✅ Result from {event['name']} received]")
                elif event["type"] == "error":
                    print(f"\n[❌ Error: {event['content']}]")
            
            print("\n") # Newline after response completes
            
        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"\nAn error occurred: {e}")

if __name__ == "__main__":
    asyncio.run(run_agent_cli())
