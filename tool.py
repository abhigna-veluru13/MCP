from __future__ import annotations

import asyncio
import json
import os
from typing import Any

import httpx
from mcp.server.fastmcp import FastMCP


DEFAULT_API_URL = "http://127.0.0.1:8000/list_oci_icons"
API_URL = os.getenv("OCI_ICONS_API_URL", DEFAULT_API_URL)


mcp = FastMCP("oci-icons")


@mcp.tool()
async def list_oci_icons() -> Any:
    """Return the OCI icons JSON from the local API exactly as received."""
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(API_URL)
            response.raise_for_status()
            return response.json()
    except httpx.ConnectError as exc:
        raise RuntimeError(
            "Could not connect to the OCI icon API. "
            f"Start the FastAPI server first with: uvicorn server:app --host 127.0.0.1 --port 8000 "
            f"or set OCI_ICONS_API_URL to a reachable endpoint. Current URL: {API_URL}"
        ) from exc
    except httpx.HTTPStatusError as exc:
        raise RuntimeError(
            f"OCI icon API returned HTTP {exc.response.status_code} for {API_URL}: "
            f"{exc.response.text}"
        ) from exc
    except httpx.HTTPError as exc:
        raise RuntimeError(f"Request to OCI icon API failed for {API_URL}: {exc}") from exc


def get_available_tool_names() -> list[str]:
    tools = getattr(mcp, "_tools", None)
    if isinstance(tools, dict) and tools:
        return list(tools.keys())
    return ["list_oci_icons"]


def print_available_tools() -> None:
    print("Available tools:")
    for tool_name in get_available_tool_names():
        print(f"- {tool_name}")


async def main() -> None:
    print_available_tools()
    print()
    try:
        result = await list_oci_icons()
    except RuntimeError as exc:
        print(f"Error: {exc}")
        return

    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    asyncio.run(main())