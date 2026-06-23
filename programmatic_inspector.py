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