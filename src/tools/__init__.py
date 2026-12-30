"""공용 MCP 도구 등록."""

from fastmcp import FastMCP

from .budget import evaluate_budget
from .slack import send_slack_approval
from .weather import get_weather


def register_all_tools(mcp: FastMCP) -> None:
    mcp.tool(evaluate_budget)
    mcp.tool(get_weather)
    mcp.tool(send_slack_approval)
