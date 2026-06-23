import asyncio
import json
from mcp.server.fastmcp import FastMCP, Context

# 1. METADATA & APPS
# The initialization sets the server metadata which the Inspector shows under the Metadata tab.
mcp = FastMCP("FullFeatureServer", dependencies=["mcp"])

# 2. TOOLS
# Appears in the 'Tools' tab. Actionable functions.
@mcp.tool()
def hello_world() -> str:
    """A basic tool. Appears in the 'Tools' tab."""
    return "Hello from the full features MCP Server!"

# 3. RESOURCES
# Appears in the 'Resources' tab. Exposes read-only data.
@mcp.resource("data://system-status")
def get_system_status() -> str:
    """Provides current system status as a resource."""
    return json.dumps({"status": "healthy", "uptime": "99.9%"})

# 4. PROMPTS
# Appears in the 'Prompts' tab. A template for LLMs to follow.
@mcp.prompt()
def analyze_data(data_type: str) -> str:
    """A prompt template for analyzing specific types of data."""
    return f"Please analyze the following {data_type} data and provide a summary of key insights:"

# 5. ROOTS
# Appears in the 'Roots' tab (client configuration). The server requests the roots.
@mcp.tool()
async def check_allowed_directories(ctx: Context) -> str:
    """Lists the roots (directories) that the client (Inspector) has allowed the server to access."""
    try:
        roots = await ctx.request_roots()
        if not roots:
            return "No roots configured by the client."
        return f"Client allowed access to: {[r.uri for r in roots]}"
    except Exception as e:
        return f"Error requesting roots: {e}. Make sure you define Roots in the Inspector first!"

# 6. SAMPLING (Server-initiated LLM calls)
# Appears under the 'Sampling' tab concept. The server asks the client's LLM to generate a response.
@mcp.tool()
async def perform_sampling(ctx: Context, prompt: str) -> str:
    """Tests the Sampling capability by asking the client's LLM to respond to a prompt."""
    try:
        # Request sampling from the client
        message = await ctx.session.create_message(
            messages=[
                {
                    "role": "user",
                    "content": {
                        "type": "text",
                        "text": prompt
                    }
                }
            ],
            max_tokens=100
        )
        return f"Sampled response from client LLM: {message.content.text}"
    except Exception as e:
        return f"Sampling failed (client might not support it or lacks API keys): {e}"

# 7. TASKS (Logging & Progress)
# "Tasks" can be monitored when a tool reports progress or logs over time.
@mcp.tool()
async def long_running_task(ctx: Context) -> str:
    """A task that reports progress. (Related to Tasks & Progress tracking)"""
    ctx.info("Starting background task...")
    for i in range(5):
        await asyncio.sleep(1)
        await ctx.report_progress(i + 1, 5)
    ctx.info("Task completed.")
    return "Task finished successfully!"

# 8. PING
# Note: Ping is automatically handled by the MCP Server SDK under the hood. 
# When you click "Ping" in the Inspector, the SDK responds automatically.

# 9. ELICITATIONS
# Elicitation allows the server to ask the user for explicit UI input. 
@mcp.tool()
def elicitation_placeholder() -> str:
    """Placeholder for Elicitation. Requires client support for user input prompts."""
    return "Elicitation is a client capability where the server asks the user for explicit text input."

# 10. AUTH
# Note: Authentication is typically handled at the transport layer (e.g., HTTP headers for SSE).
# FastMCP doesn't directly manage user auth out of the box; it's handled by your FastAPI or proxy server.

if __name__ == "__main__":
    # Run the server using STDIO
    # To test: npx @modelcontextprotocol/inspector python full_features_server.py
    mcp.run(transport="stdio")
