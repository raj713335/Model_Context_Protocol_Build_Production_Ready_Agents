import asyncio
import os
from langchain_anthropic import ChatAnthropic
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_mcp_adapters.tools import load_mcp_tools


async def run_langchain_agent():
    # Ensure API Key is set
    if "ANTHROPIC_API_KEY" not in os.environ:
        print("Please set the ANTHROPIC_API_KEY environment variable.")
        return

    print("Connecting to MCP server...")
    async with MultiServerMCPClient() as client:
        # Connect to our local server via STDIO
        await client.connect_stdio_server(
            name="explainer-server",
            command="python",
            args=["server_stdio.py"],
        )
        
        # Load tools
        print("Loading tools...")
        tools = await load_mcp_tools(client)
        print(f"Loaded {len(tools)} tools.")
        
        # Initialize LLM
        llm = ChatAnthropic(model="claude-3-5-sonnet-20241022")
        llm_with_tools = llm.bind_tools(tools)
        
        # Test tool calling
        question = "Can you calculate the sum of 45 and 99?"
        print(f"Asking LLM: {question}")
        response = await llm_with_tools.ainvoke(question)
        
        print("\nLLM Response / Tool Calls:")
        print(response.tool_calls)

if __name__ == "__main__":
    asyncio.run(run_langchain_agent())
