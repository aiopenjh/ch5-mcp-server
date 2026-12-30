"""공용 MCP 서버의 SSE 진입점."""

import os
from pathlib import Path

from dotenv import load_dotenv
from fastmcp import FastMCP

from .tools import register_all_tools


def main() -> None:
    load_dotenv(Path(__file__).resolve().parents[1] / ".env")
    mcp = FastMCP("CommonMCPServer")
    register_all_tools(mcp)
    mcp.run(
        transport="sse",
        host=os.getenv("MCP_HOST", "127.0.0.1"),
        port=int(os.getenv("MCP_PORT", "8001")),
    )


if __name__ == "__main__":
    main()
