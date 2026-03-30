import sys
import traceback

from fastmcp import FastMCP

try:
    from .entry_prompt import nb_entry_prompt
    from .tools import (
        nb_get_api_status,
        nb_get_data,
        nb_get_dataflow_structure,
        nb_get_exchange_rate,
        nb_get_policy_rate,
        nb_list_dataflows,
    )
    from .config import SERVER_PORT
except ImportError:
    from entry_prompt import nb_entry_prompt
    from tools import (
        nb_get_api_status,
        nb_get_data,
        nb_get_dataflow_structure,
        nb_get_exchange_rate,
        nb_get_policy_rate,
        nb_list_dataflows,
    )
    from config import SERVER_PORT


mcp: FastMCP = FastMCP("NorgesBankServer")

mcp.tool()(nb_get_api_status)
mcp.tool()(nb_list_dataflows)
mcp.tool()(nb_get_dataflow_structure)
mcp.tool()(nb_get_data)
mcp.tool()(nb_get_exchange_rate)
mcp.tool()(nb_get_policy_rate)

mcp.prompt()(nb_entry_prompt)


def main() -> None:
    transport = "stdio" if "--stdio" in sys.argv else "streamable-http"
    print(f"[NB MCP] Starting NorgesBankServer on {transport}...", file=sys.stderr)
    try:
        if transport == "stdio":
            mcp.run("stdio")
        else:
            mcp.run("streamable-http", host="0.0.0.0", port=SERVER_PORT)
        print("[NB MCP] Finished", file=sys.stderr)
    except Exception as exc:
        print(f"[NB MCP] Error: {exc}", file=sys.stderr)
        traceback.print_exc(file=sys.stderr)
    finally:
        print("[NB MCP] Exiting...", file=sys.stderr)


if __name__ == "__main__":
    main()
