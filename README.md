# MCP Protocol Explainer Project

This project demonstrates various features of the Model Context Protocol (MCP) using Python.

## Files Overview
* `server_stdio.py`: A complete MCP server using the standard input/output (STDIO) transport. Features tools, resources, prompts, logging, progress notifications, and roots (security).
* `server_fastapi.py`: Demonstrates how to mount an MCP server inside a FastAPI application using Streamable HTTP (SSE) transport.
* `langchain_agent.py`: Shows how to connect a LangChain agent to an MCP server using `langchain-mcp-adapters`.
* `inspector_client.py`: A programmatic client to inspect your MCP server's exposed tools, resources, and prompts.
* `requirements.txt`: Python dependencies needed to run these examples.

## Setup
1. Create a virtual environment:
   ```bash
   python -m venv venv
   .\venv\Scripts\activate
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Running the Examples

### 1. STDIO Server & Inspector
The `server_stdio.py` runs over STDIO, which means it doesn't open a port. Instead, you run a client that talks to it.
Test it with the custom inspector client:
```bash
python inspector_client.py
```
Or test it with the official MCP Inspector tool:
```bash
npx @modelcontextprotocol/inspector python server_stdio.py
```

### 2. FastAPI SSE Server
Run the FastAPI application with Uvicorn:
```bash
uvicorn server_fastapi:app --reload
```
Once running, the MCP SSE endpoints are available at `/mcp/sse` and `/mcp/messages`. Standard FastAPI endpoints like `/api/health` are also available.

To test the running SSE server with the official MCP Inspector, use:
```bash
npx @modelcontextprotocol/inspector --transport sse --url http://127.0.0.1:8000/mcp/sse
```

### 3. LangChain Agent
Run the LangChain agent (requires `ANTHROPIC_API_KEY` environment variable):
```bash
# set ANTHROPIC_API_KEY=your_key
python langchain_agent.py
```