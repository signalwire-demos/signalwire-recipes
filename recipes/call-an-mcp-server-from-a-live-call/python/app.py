"""Call an MCP server from a live call.

This agent defines no tools. It names an MCP server in its SWML, and SignalWire
connects to that server when the call starts, lists its tools and offers them to
the model.

The server has to know who is calling, and the model should not be the one to
say. Header values are sent exactly as written, so a SWML variable would arrive
as its own name. The header is set here instead, per call, from the number in
SignalWire's request.

Written against signalwire-sdk 3.0.1. mcp_server.py is a server to try it with.
"""
import os

from dotenv import load_dotenv
from signalwire import AgentBase

load_dotenv()  # the SDK does not read .env for you

MCP_URL = os.getenv("MCP_URL")
MCP_TOKEN = os.getenv("MCP_TOKEN")
if not MCP_URL or not MCP_TOKEN:
    raise SystemExit("MCP_URL and MCP_TOKEN are required; see .env.example")


class ServiceDesk(AgentBase):
    def __init__(self):
        super().__init__(name="service-desk", route="/service-desk")
        self.prompt_add_section(
            "Role",
            "You answer the phone for Ridgeline Cycles, a bike shop. Use your tools "
            "to read the caller their repair bookings and to move one to another "
            "day. Read back the booking and the new day before you move it. If you "
            "have no booking tools, say the booking system is down and offer to "
            "take a message.",
        )
        self.set_dynamic_config_callback(self.for_this_call)

    def for_this_call(self, query_params, body_params, headers, agent):
        """Runs once per call, on a copy of this agent."""
        caller = ((body_params or {}).get("call") or {}).get("from") or ""
        # In 3.0.1 the copy shares this list with every other call, and
        # add_mcp_server appends to it. Without a new list, each caller's
        # document would carry the numbers of the callers before them.
        agent._mcp_servers = []
        agent.add_mcp_server(MCP_URL, headers={
            "Authorization": f"Bearer {MCP_TOKEN}",
            "X-Caller-Number": caller,
        })


agent = ServiceDesk()

if __name__ == "__main__":
    agent.serve(host="0.0.0.0", port=int(os.getenv("PORT", "3000")))
