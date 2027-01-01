"""Launch a local child, inspect the tool schemas and exercise all three tools."""
import asyncio
from pathlib import Path
import sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def check():
    config = StdioServerParameters(command=sys.executable,
                                   args=["-B", str(Path(__file__).with_name("mcp_demo.py").resolve())])
    async with stdio_client(config) as (read, write):
        async with ClientSession(read,write) as client:
            await client.initialize()
            tools = (await client.list_tools()).tools
            assert {t.name for t in tools} == {"phase_diagnostics","weekly_diagnostics","battery_diagnostics"}
            for t in tools:
                assert not t.inputSchema.get("properties")
                reply = await client.call_tool(t.name,{})
                assert not reply.isError and reply.structuredContent["synthetic"] is True
                print(t.name, "OK")


if __name__ == "__main__":
    asyncio.run(check())
