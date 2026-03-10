import json
from typing import List, AsyncGenerator
from fastapi import FastAPI, Request
from fastapi.responses import StreamingResponse, HTMLResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn
import os

from google_agent import (
    chat_generator, 
    SYSTEM_PROMPT, 
    get_auth_url, 
    save_credentials
)

app = FastAPI(title="Aki - AI Workspace Assistant")

# Enable CORS for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatMessage(BaseModel):
    role: str
    content: str
    tool_calls: list = None
    tool_call_id: str = None
    name: str = None

class ChatRequest(BaseModel):
    messages: List[ChatMessage]

async def event_generator(messages_dict: List[dict]):
    """Yields SSE data events from the agent generator."""
    async for event in chat_generator(messages_dict):
        yield f"data: {json.dumps(event)}\n\n"

@app.post("/chat")
async def chat(request: ChatRequest):
    history = [m.model_dump(exclude_none=True) for m in request.messages]
    
    # Inject fresh system prompt if missing or outdated
    if not any(m['role'] == 'system' for m in history):
        history.insert(0, {"role": "system", "content": SYSTEM_PROMPT})
        
    return StreamingResponse(event_generator(history), media_type="text/event-stream")

# --- Main UI ---
@app.get("/", response_class=FileResponse)
async def home():
    return "static/index.html"

# --- Original OAuth Endpoints ---
@app.get("/auth", response_class=HTMLResponse)
async def auth_page():
    auth_url = get_auth_url()
    return f"""
    <html>
        <body style="font-family: sans-serif; display: flex; align-items: center; justify-content: center; height: 100vh; background: #f9fafb;">
            <div style="text-align: center; background: white; border: 1px solid #e5e7eb; padding: 3rem; border-radius: 1.5rem; box-shadow: 0 10px 15px -3px rgba(0,0,0,0.1);">
                <div style="background: #4f46e5; width: 4rem; height: 4rem; border-radius: 1rem; color: white; display: flex; align-items: center; justify-content: center; font-size: 2rem; font-weight: bold; margin: 0 auto 1.5rem;">A</div>
                <h1 style="color: #111827; margin-bottom: 0.5rem;">Google Account Authorization</h1>
                <p style="color: #4b5563; margin-bottom: 2rem;">Aki needs permission to manage your Gmail and Calendar.</p>
                <a href="{auth_url}" style="background: #4f46e5; color: white; padding: 0.75rem 2rem; text-decoration: none; border-radius: 0.75rem; font-weight: bold; font-size: 1rem; box-shadow: 0 4px 6px -1px rgba(79, 70, 229, 0.4);">Authorize Aki</a>
            </div>
        </body>
    </html>
    """

@app.get("/oauth2callback")
async def oauth2callback(code: str):
    save_credentials(code)
    return """
    <html>
        <body style="font-family: sans-serif; display: flex; align-items: center; justify-content: center; height: 100vh; background: #f9fafb;">
            <div style="text-align: center; background: white; border: 1px solid #e5e7eb; padding: 3rem; border-radius: 1.5rem; shadow: 0 10px 15px -3px rgba(0,0,0,0.1);">
                <div style="background: #10b981; width: 4rem; height: 4rem; border-radius: 50%; color: white; display: flex; align-items: center; justify-content: center; font-size: 2rem; font-weight: bold; margin: 0 auto 1.5rem;">✓</div>
                <h1 style="color: #065f46; margin-bottom: 0.5rem;">Authentication Successful!</h1>
                <p style="color: #4b5563; margin-bottom: 2rem;">Tokens saved. You can now return to the Assistant.</p>
                <a href="/" style="color: #4f46e5; font-weight: bold; text-decoration: none;">Go to Assistant →</a>
            </div>
        </body>
    </html>
    """

if __name__ == "__main__":
    # Use string reference "server:app" to enable hot-reloading
    uvicorn.run("server:app", host="0.0.0.0", port=8000, reload=True)
