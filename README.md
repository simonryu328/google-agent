# Aki: Google Workspace Agent Architecture

This document describes the technical architecture and module structure of Aki, an agentic AI assistant for Google Workspace.

## Project Structure

```
.
├── google_agent/           # Core logic package
│   ├── agent.py            # Asynchronous agentic loop and streaming logic
│   ├── tools.py            # Google API tool definitions and Pydantic schemas
│   ├── auth.py             # Google OAuth2 authentication flow
│   ├── prompts.py          # System prompt and instruction set
│   └── __init__.py         # Package exports
├── static/                 # Frontend assets
│   └── index.html          # Web interface (SSE client)
├── server.py               # FastAPI server (Web entry point)
├── main.py                 # CLI interface (Terminal entry point)
├── docs/                   # Technical documentation
└── tests/                  # Unit and integration tests
```

## Module Overviews

### 1. google_agent.agent
The core of the system is an asynchronous generator `chat_generator`. It implements a ReAct (Reason + Act) loop that:
- Maintains conversation state in a sequential message list.
- Interleaves LLM generation with local tool execution.
- Parses streaming tool calls from the model output.
- Appends tool results back to the history to allow the model to observe and re-plan.
- Yields structured events (content, tool_call, tool_result, status) to the transport layer.

### 2. google_agent.tools
Defines the capabilities available to the LLM. 
- Uses Pydantic for both input validation and output standardization.
- Converts Google API responses into concise dictionaries to minimize token usage in conversation history.
- Exports `TOOLS_SCHEMA` (OpenAI format) and `available_functions` (mapping names to callables).

### 3. google_agent.auth
Handles the Google OAuth2 flow.
- Manages local `token.json` caching.
- Provides a headless authentication flow for the CLI and a web-based flow for the server.
- Refreshes expired credentials automatically.

### 4. Transport Layers
- **FastAPI (server.py)**: Serves the web UI and provides a Server-Sent Events (SSE) endpoint at `/chat`.
- **CLI (main.py)**: A lightweight wrapper around the agent package for terminal-based interaction.

## Technical Details

### Streaming and SSE
The web UI uses EventSource to consume the `/chat` endpoint. The stream follows a specific protocol:
- `content`: Incremental text segments (including `<thought>` blocks).
- `tool_call`: Notifications that a tool has been requested.
- `tool_result`: The output of a completed tool execution.
- `status`: Meta-information about the agent's current state (e.g., "Resuming thought...").

### Stateless Logic
The LLM is stateless. Continuity is achieved by re-sending the entire message history (System Prompt + User Input + Assistant Thoughts + Tool Results) on every iteration of the agentic loop.

### Concurrency
The system is built on `asyncio` to handle non-blocking I/O for LLM streaming and concurrent Google API requests.
