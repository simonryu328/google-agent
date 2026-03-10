import json
import litellm
from typing import List, AsyncGenerator, Dict, Any
from .tools import available_functions, TOOLS_SCHEMA

MODEL_NAME = "anthropic/claude-3-haiku-20240307"

async def chat_generator(messages: List[Dict[str, Any]]) -> AsyncGenerator[Dict[str, Any], None]:
    """
    Core Agentic Loop for Streaming.
    Calls the LLM, handles tools, and yields events to the caller.
    """
    max_iterations = 5
    current_iteration = 0
    
    while current_iteration < max_iterations:
        current_iteration += 1
        
        # Call the model with streaming=True
        response = litellm.completion(
            model=MODEL_NAME,
            messages=messages,
            tools=TOOLS_SCHEMA,
            stream=True
        )

        full_content = ""
        tool_calls_buffer = []

        # Iterate over the stream chunks
        for chunk in response:
            delta = chunk.choices[0].delta
            
            # Handle Text Chunks (Thinking or final answer)
            if delta.content:
                full_content += delta.content
                yield {"type": "content", "delta": delta.content}
            
            # Handle Tool Call Chunks
            if delta.tool_calls:
                for t in delta.tool_calls:
                    if len(tool_calls_buffer) <= t.index:
                        tool_calls_buffer.append(t)
                    else:
                        if t.function and t.function.arguments:
                            if tool_calls_buffer[t.index].function.arguments is None:
                                tool_calls_buffer[t.index].function.arguments = ""
                            tool_calls_buffer[t.index].function.arguments += t.function.arguments

        # End of stream for this turn
        if not tool_calls_buffer:
            messages.append({"role": "assistant", "content": full_content})
            break

        # Process Tool Calls
        assistant_msg = {
            "role": "assistant",
            "content": full_content,
            "tool_calls": [t.model_dump() for t in tool_calls_buffer]
        }
        messages.append(assistant_msg)
        
        for tool_call in tool_calls_buffer:
            func_name = tool_call.function.name
            func_args = json.loads(tool_call.function.arguments)
            
            yield {"type": "tool_call", "name": func_name, "args": func_args}

            try:
                func_to_call = available_functions[func_name]
                result = func_to_call(**func_args)
            except Exception as e:
                result = f"Error: {str(e)}"
            
            yield {"type": "tool_result", "name": func_name, "result": result}

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "name": func_name,
                "content": json.dumps(result)
            })
            
        yield {"type": "status", "content": "Resuming thought..."}

    if current_iteration >= max_iterations:
        yield {"type": "error", "content": "Max iterations reached."}
