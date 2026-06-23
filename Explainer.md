# Model Context Protocol (MCP) Code Explainer

The Model Context Protocol (MCP) is an open standard that connects AI models to various data sources and tools. This explainer covers how to implement the core features of MCP using Python, specifically utilizing the popular `mcp` SDK and its `FastMCP` interface.

## 1. Defining Tools with MCP
Tools allow the AI to perform actions or compute results. Here is an example of defining tools using `FastMCP`.

```python
from mcp.server.fastmcp import FastMCP

# Initialize the server
mcp = FastMCP("ExplainerServer")

@mcp.tool()
def calculate_sum(a: int, b: int) -> int:
    """Add two numbers together. This description helps the LLM know when to use it."""
    return a + b

@mcp.tool()
def fetch_weather(location: str) -> str:
    """Fetch the current weather for a given location."""
    # Imagine making an API call here
    return f"The weather in {location} is sunny."
```

## 2. Defining Resources
Resources expose read-only data to the LLM, similar to a filesystem.

```python
@mcp.resource("config://app-settings")
def get_settings() -> str:
    """Provides application configuration settings to the LLM."""
    return '{"theme": "dark", "version": "1.0.0"}'

@mcp.resource("file://logs/latest.log")
def read_latest_log() -> str:
    """Read the latest log file."""
    return "Error: Database connection timeout."
```

## 3. Defining Prompts
Prompts are reusable templates that the server provides to the client.

```python
@mcp.prompt()
def code_review(code: str) -> str:
    """Prompt template for reviewing code."""
    return f"Please act as a senior developer and review the following code for bugs and security issues:\n\n```\n{code}\n```"
```

## 4. Logging and Progress Notifications
MCP supports sending log messages and progress updates back to the client during long-running tool operations.

```python
import asyncio
from mcp.server.fastmcp import Context

@mcp.tool()
async def process_large_data(dataset_id: str, ctx: Context) -> str:
    """A long running task that reports progress and logs."""
    
    # Send a log message
    ctx.info(f"Starting processing for dataset {dataset_id}")
    
    total_steps = 5
    for step in range(total_steps):
        await asyncio.sleep(1) # Simulate work
        
        # Log debug information
        ctx.debug(f"Completed step {step + 1}")
        
        # Send progress notification (current_step, total_steps)
        await ctx.report_progress(step + 1, total_steps)
        
    ctx.info("Processing complete")
    return "Dataset processed successfully!"
```

## 5. Securing File Access with Roots
"Roots" allow the client to specify which directories the server is allowed to access. This is crucial for security.

```python
import os
from mcp.server.fastmcp import Context

@mcp.tool()
async def read_workspace_file(filename: str, ctx: Context) -> str:
    """Read a file, but only if it falls within the client-provided roots."""
    
    # Request the approved roots from the client
    roots = await ctx.request_roots()
    
    # Check if the requested file is within any of the allowed roots
    # Note: In a real app, use robust path resolution (e.g., pathlib.Path.resolve)
    is_allowed = False
    for root in roots:
        if filename.startswith(root.uri.replace("file://", "")):
            is_allowed = True
            break
            
    if not is_allowed:
        raise ValueError(f"Access to {filename} is denied. Outside of allowed roots.")
        
    with open(filename, "r") as f:
        return f.read()
```

## 6. Transports: STDIO vs. Streamable HTTP (SSE)
MCP supports multiple transports. 

### STDIO Transport
This is the default for local integrations (e.g., Claude Desktop). The server reads from `stdin` and writes to `stdout`.

```python
# To run as STDIO
if __name__ == "__main__":
    mcp.run(transport="stdio")
```

### Streamable HTTP (SSE) Transport
For network access, MCP uses Server-Sent Events (SSE). 

```python
# To run as an SSE Server on port 8000
if __name__ == "__main__":
    mcp.run(transport="sse", port=8000)
```

## 7. FastAPI Endpoint Integration
You can embed an MCP server inside a standard FastAPI application.

```python
from fastapi import FastAPI
from mcp.server.fastmcp import FastMCP

app = FastAPI(title="My API with MCP")
mcp = FastMCP("MyServer")

@mcp.tool()
def hello() -> str:
    return "Hello from MCP!"

# Mount the MCP Server into FastAPI
# This automatically creates the SSE endpoints (typically at /mcp/sse and /mcp/messages)
app.mount("/mcp", mcp.get_asgi_app())

@app.get("/api/health")
def health_check():
    return {"status": "ok"}
```

## 8. LangChain Integration
You can use `langchain-mcp-adapters` to connect an LLM to an MCP Server.

```python
import asyncio
from langchain_anthropic import ChatAnthropic
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_mcp_adapters.tools import load_mcp_tools

async def run_langchain_agent():
    # Initialize the client connecting to our local STDIO server
    async with MultiServerMCPClient() as client:
        await client.connect_stdio_server(
            name="explainer-server",
            command="python",
            args=["server.py"], # Your MCP server script
        )
        
        # Load tools exposed by the MCP server
        tools = await load_mcp_tools(client)
        
        # Bind the tools to a LangChain model
        llm = ChatAnthropic(model="claude-3-5-sonnet-20241022")
        llm_with_tools = llm.bind_tools(tools)
        
        # Invoke the LLM
        response = await llm_with_tools.ainvoke("Can you calculate the sum of 45 and 99?")
        print(response)

# asyncio.run(run_langchain_agent())
```

## 9. Code for Server Inspector
The MCP Inspector is an official web UI for testing your server. While it's typically run via `npx`, you can create a simple programmatic client (inspector) in Python to test your server.

```python
# programmatic_inspector.py
import asyncio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def inspect_server():
    server_params = StdioServerParameters(
        command="python",
        args=["server.py"],
        env=None
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            
            # List Tools
            tools = await session.list_tools()
            print("--- Available Tools ---")
            for tool in tools.tools:
                print(f"- {tool.name}: {tool.description}")

            # List Resources
            resources = await session.list_resources()
            print("\n--- Available Resources ---")
            for res in resources.resources:
                print(f"- {res.uri}: {res.name}")
                
            # List Prompts
            prompts = await session.list_prompts()
            print("\n--- Available Prompts ---")
            for prompt in prompts.prompts:
                print(f"- {prompt.name}: {prompt.description}")

if __name__ == "__main__":
    asyncio.run(inspect_server())
```

### Official Web Inspector
To use the official web-based inspector to test your STDIO server, simply run this command in your terminal:

```bash
npx @modelcontextprotocol/inspector python server_stdio.py
```

To test the FastAPI (SSE) server, you can use the inspector to connect via SSE:

```bash
npx @modelcontextprotocol/inspector --transport sse --url http://127.0.0.1:8000/mcp/sse
```

This will start a local web server (usually at `http://localhost:5173`) where you can interactively test tools, prompts, and resources.

#### Inspector UI Tabs Explained
When you open the MCP Inspector web UI, you will see a navigation bar with several tabs that map to the protocol's capabilities:

* **Resources**: Read static or dynamic data exposed by the server (e.g., config files, database logs). You can fetch the contents of any URI exposed here.
* **Prompts**: View and execute predefined prompt templates. The inspector will ask you for any required arguments and return the formatted prompt.
* **Tools**: A list of actionable functions the LLM can call. You can manually enter JSON arguments to test these tools in isolation and view the output.
* **Tasks**: Manage or view background processes and tasks handled by the server.
* **Apps**: Integration points or specific application contexts for the server.
* **Ping**: Send a basic health-check ping from the client to the server to verify the connection is active and responsive.
* **Sampling**: Test the "Create Message" feature where the server requests the client to sample from the LLM (i.e., a server-initiated LLM interaction).
* **Elicitations**: Where the server prompts the client to elicit direct user input or UI interactions.
* **Roots**: Configure the root directories that the server can access. **Important**: You must define roots here before testing tools that call `ctx.request_roots()` (like our file reader tool).
* **Auth**: Configure authentication parameters to test secure server endpoints.
* **Metadata**: Inspect the server's initialization data, including capabilities, server version, and supported MCP protocol features.
